"""A model behind a chat-completions endpoint, driving the robot one tool pose per round (profile R2).

Where the model runs is a URL. A local server for open weights and a remote service look the same from here.
Settings come with the policy name, or else from the environment variable named beside each:
    --policy endpoint:<model>[,wrench=on][,reasoning=on][,temperature=0][,max_tokens=4096][,seed=0][,rounds=40]
                             [,log=<file.jsonl>][,url=<base url>]
    SOLARBENCH_ENDPOINT_URL        the server's base address, ending in /v1 (or url=)
    SOLARBENCH_ENDPOINT_LOG        a JSON-lines file that gets one line per call (or log=)
    SOLARBENCH_ENDPOINT_KEY        sent as a bearer token if set; never stored, logged or written to a result
``reasoning`` asks the server's chat template to let the model think first (``enable_thinking``), or not.
``rounds`` caps the calls per episode; once it is reached the robot holds until the episode ends.

What the model reads: the description of its body and how to reply (the system message), the work order, then one
message per round with the selected channels as text. Its own earlier replies stay in the conversation, so each
request extends the last and a server's prompt cache keeps the prefix. What it writes: reasoning if it wishes, then
one JSON object, which becomes one ``TOOL_POSE`` or ``DONE`` record (docs/interface.md, section 4). A reply that
cannot be read is asked for once more; if that one cannot be read either, no command is sent, the call is counted
as unreadable, and the model is told so in the next round.
"""

from __future__ import annotations

import json
import math
import os
import re
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

import numpy as np
import torch

from solarbench import wire
from solarbench.agents import prompts, register, select

REPLY = """
## Commands
Each round you send one command: a pose for the tool frame, in the base frame. The arm moves the tool there within \
its limits and stops when it arrives, when it can go no further, or when the command's time runs out. You are then \
told how the command ended and what the robot senses, and asked for the next command.

Reason as you wish, then end your reply with one line of JSON and nothing after it:
{"position": [x, y, z], "quaternion": [x, y, z, w]}
or, when the job is finished or cannot be finished:
{"done": true}
"""
AGAIN = 'That reply did not end with a command that could be read. Send only the line of JSON.'
UNREAD = "Your last reply did not end with a command that could be read.\n"
ENDED = {wire.OK: "arrived", wire.STALLED: "stalled before arriving", wire.TIMED_OUT: "ran out of time",
         wire.PREEMPTED: "was dropped", wire.UNKNOWN: "was refused: unknown command",
         wire.INVALID: "was refused: invalid argument", wire.FULL: "was refused: queue full"}
ENCODING = "text, 4 decimals"
OPTIONS = {"wrench": "off", "reasoning": "on", "temperature": "0", "max_tokens": "4096", "seed": "0", "rounds": "40",
           "log": "", "url": ""}
_DECODER = json.JSONDecoder()


def _last_object(reply: str):
    """The JSON object that ends ``reply`` (after any reasoning, and ignoring a code fence around it), or ``None``."""
    text = re.sub(r"<think>.*?</think>", "", reply, flags=re.DOTALL).strip().strip("`").strip()
    for start in (i for i in range(len(text) - 1, -1, -1) if text[i] == "{"):
        try:
            data, end = _DECODER.raw_decode(text, start)
        except ValueError:
            continue
        return data if not text[end:].strip() else None
    return None


def parse(reply: str) -> tuple[int, list[float]] | None:
    """The opcode and arguments of the command that ends a reply, or ``None`` if it does not end with one."""
    data = _last_object(reply)
    if not isinstance(data, dict):
        return None
    if data.get("done") is True:
        return wire.DONE, []
    position, quaternion = data.get("position"), data.get("quaternion")
    if not (isinstance(position, list) and isinstance(quaternion, list) and (len(position), len(quaternion)) == (3, 4)):
        return None
    numbers = [*position, *quaternion]
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in numbers):
        return None
    norm = math.sqrt(sum(x * x for x in quaternion))
    if norm < 1e-6:
        return None
    return wire.TOOL_POSE, [*map(float, position), *(x / norm for x in quaternion)]


def describe(catalogue: dict, layout: wire.Layout, frame: dict[str, np.ndarray], env: int, sent: int | None) -> str:
    """One environment's frame as text: the tick, how the last command ended, then each field of each channel."""
    lines = [f"tick {int(frame['clock'][env]['tick'])}"]
    for record in frame["completions"][env][::-1] if "completions" in frame else ():
        if sent is not None and record["id"] == sent and record["opcode"] == wire.TOOL_POSE:
            status, result = int(record["status"]), record["result"]
            ended = ENDED.get(status, f"ended with status {status}")
            lines.append(f"your last command {ended}, {result[0]:.4f} m and {result[1]:.4f} rad from its target")
            if "wrench" in frame:
                lines.append(f"at its end: force {result[2]:.4f} N, torque about tool z {result[3]:.4f} N*m")
            break
    by_name = {channel["name"]: channel for channel in catalogue["channels"]}
    for name, _, _ in layout.blocks:
        for field in by_name[name].get("fields", ()):
            values = frame[name][env][field["start"] : field["start"] + field["count"]]
            lines.append(f"{field['name']} [{field['unit']}]: " + ", ".join(f"{value:.4f}" for value in values))
    return "\n".join(lines)


WAIT_S = 30.0


def post(url: str, body: dict) -> dict:
    """One chat-completions request. A server that is restarting gets a minute, and one that says it is busy (429)
    gets ten waits; any other error it answers with stops the run."""
    headers = {"Content-Type": "application/json"}
    if key := os.environ.get("SOLARBENCH_ENDPOINT_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(url, json.dumps(body).encode(), headers)
    unreachable = busy = 0
    while True:
        try:
            with urllib.request.urlopen(request, timeout=1800) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            busy += 1
            if error.code != 429 or busy > 10:
                raise
            after = error.headers.get("Retry-After", "")
            time.sleep(float(after) if after.isdigit() else WAIT_S)
        except (urllib.error.URLError, ConnectionError):
            unreachable += 1
            if unreachable > 2:
                raise
            time.sleep(WAIT_S)


class EndpointPolicy:
    def __init__(self, arg: str, catalogue: dict):
        model, *given = arg.split(",")
        given = dict(option.split("=", 1) for option in given)
        if not model or set(given) - set(OPTIONS):
            raise ValueError(f"endpoint:<model>[,{'][,'.join(f'{k}=' for k in OPTIONS)}], got {arg!r}")
        options = {k: given.get(k, os.environ.get(f"SOLARBENCH_ENDPOINT_{k.upper()}", v)) for k, v in OPTIONS.items()}
        if not options["url"]:
            raise ValueError("no endpoint: set SOLARBENCH_ENDPOINT_URL or pass url=")
        self._url = options["url"].rstrip("/") + "/chat/completions"
        self._log, self._log_lock = options["log"], threading.Lock()
        wrench, reasoning = options["wrench"] == "on", options["reasoning"] == "on"
        offered = {channel["name"] for channel in catalogue["channels"]}
        wanted = ["proprio", *(["wrench"] if wrench else []), *(["completions"] if "completions" in offered else [])]
        self.selection = {**select(catalogue, *wanted), "depth": 1, "wake": "idle"}
        self.name = ("endpoint-" + re.sub(r"[^A-Za-z0-9.]+", "-", model) + ("-force" if wrench else "-noforce")
                     + ("" if reasoning else "-noreasoning"))
        local = urlparse(self._url).hostname in ("localhost", "127.0.0.1", "::1")
        # what a result has to say about the model (docs/interface.md, section 10): not the address, not the key
        self.settings = {"model": model, "endpoint": "local" if local else "remote", "encoding": ENCODING,
                         "reasoning": reasoning, "temperature": float(options["temperature"]),
                         "max_tokens": int(options["max_tokens"]), "seed": int(options["seed"]),
                         "rounds": int(options["rounds"])}
        self._catalogue, self._layout = catalogue, wire.Layout(catalogue, self.selection)
        self._system = prompts.body(catalogue["task"], wrench) + REPLY
        self._messages: dict[int, list[dict]] = {}
        self._sent: dict[int, int | None] = {}  # id of the last command each environment sent
        self._episode: dict[int, int] = {}  # how many episodes each environment has started
        self._unread: set[int] = set()
        self.calls: dict[int, list[dict]] = {}  # per environment, one entry per call in the episode under way
        self.finished: list[list[dict]] = []  # the calls of each episode that has ended, in the order they ended
        self._pool: ThreadPoolExecutor | None = None

    def reset(self, env_ids, work_orders):
        for env, work_order in zip(torch.as_tensor(env_ids).tolist(), work_orders, strict=True):
            if self.calls.get(env):
                self.finished.append(self.calls[env])
            self._messages[env] = [{"role": "system", "content": self._system}, {"role": "user", "content": work_order}]
            self._sent[env], self.calls[env] = None, []
            self._episode[env] = self._episode.get(env, -1) + 1
            self._unread.discard(env)

    def _post(self, messages: list[dict]) -> dict:
        s = self.settings
        body = {"model": s["model"], "messages": messages, "temperature": s["temperature"],
                "max_tokens": s["max_tokens"], "seed": s["seed"],
                "chat_template_kwargs": {"enable_thinking": s["reasoning"]}}
        return post(self._url, body)

    def _ask(self, env: int, text: str, tick: int) -> tuple[int, list[float]] | None:
        messages = self._messages[env]
        messages.append({"role": "user", "content": text})
        command = None
        for retry in (False, True):
            started = time.perf_counter()
            answer = self._post(messages)
            choice = answer["choices"][0]
            message = choice["message"]
            reply, thought = message.get("content") or "", message.get("reasoning_content") or ""
            messages.append({"role": "assistant", "content": reply})
            command, usage = parse(reply), answer.get("usage", {})
            call = {"wall_s": time.perf_counter() - started, "tokens_read": usage.get("prompt_tokens"),
                    "tokens_written": usage.get("completion_tokens"),
                    "tokens_cached": (usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
                    "finish": choice.get("finish_reason"), "parsed": command is not None, "retry": retry}
            self.calls[env].append(call)
            self._write_log(env, tick, call, reply, thought, command)
            if command is not None:
                break
            if not retry:
                messages.append({"role": "user", "content": AGAIN})
        return command

    def _write_log(self, env, tick, call, reply, thought, command) -> None:
        if not self._log:
            return
        line = {"env": env, "episode_on_env": self._episode[env], "round": len(self.calls[env]), "tick": tick,
                **call, "reply": reply, "reasoning_chars": len(thought), "reasoning": thought,
                "command": None if command is None else [command[0], [round(x, 5) for x in command[1]]]}
        with self._log_lock, open(self._log, "a") as f:  # requests for several environments end at once
            f.write(json.dumps(line) + "\n")

    def act(self, obs):
        frame = {name: array.cpu().numpy() for name, array in obs.items()}
        frame["clock"] = np.ascontiguousarray(frame["clock"]).view(wire.CLOCK)[:, 0]
        if "completions" in frame:
            frame["completions"] = np.ascontiguousarray(frame["completions"]).view(wire.COMPLETION)[..., 0]
        clock = frame["clock"]
        records = np.zeros((len(clock), 1), wire.COMMAND)
        rounds = self.settings["rounds"]
        awake = [env for env in range(len(clock)) if clock[env]["flags"] & wire.AWAKE
                 and sum(not call["retry"] for call in self.calls[env]) < rounds]
        if not awake:
            return None
        texts = []
        for env in awake:
            text = describe(self._catalogue, self._layout, frame, env, self._sent[env])
            texts.append(UNREAD + text if env in self._unread else text)
        ticks = [int(clock[env]["tick"]) for env in awake]
        self._pool = self._pool or ThreadPoolExecutor(max_workers=len(clock))
        for env, command in zip(awake, self._pool.map(self._ask, awake, texts, ticks), strict=True):
            if command is None:
                self._unread.add(env)
                continue
            self._unread.discard(env)
            self._sent[env] = (self._sent[env] or 0) + 1
            record = records[env, 0]
            record["opcode"], record["id"], record["based_on"] = command[0], self._sent[env], clock[env]["tick"]
            record["args"][: len(command[1])] = command[1]
        return torch.from_numpy(records.view("<i4").reshape(len(clock), 1, 16)).to(obs["clock"].device)


register("endpoint")(EndpointPolicy)
