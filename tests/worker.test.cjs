const assert = require("node:assert/strict");
const path = require("node:path");
const test = require("node:test");
const { setTimeout: delay } = require("node:timers/promises");
const { Worker } = require(path.resolve(process.env.DSNA_SOURCE ?? path.join(__dirname, "../source"), "analysis-worker.js"));

const python = process.env.DSNA_PYTHON ?? "python3";
const script = path.join(__dirname, "worker-fixture.py");
const token = { isCancellationRequested: false, onCancellationRequested: () => ({dispose() {}}) };

function worker(t, timeout = 250) {
    const log = [];
    const instance = new Worker(script, {
        log: message => log.push(message),
        ready() {},
        failed: (python, message) => log.push(message),
    }, timeout);
    t.after(() => instance.dispose());
    return { instance, log };
}

test("shares the process across requests and closes the readline interface on dispose", async t => {
    const {instance} = worker(t);
    const results = await Promise.all(["receiver", "library-options", "library-members"].map(mode =>
        instance.complete(python, {mode}, token)));
    assert.deepEqual(results.map(([pid]) => pid), Array(3).fill(instance.child.pid));
    const reader = instance.reader;
    instance.dispose();
    assert.equal(reader.closed, true);
    assert.deepEqual(await instance.complete(python, {}, token), []);
});

test("one timeout resolves only that request and keeps the child", async t => {
    const {instance} = worker(t);
    await instance.start(python);
    const child = instance.child;
    const slow = instance.complete(python, {duration: 0.32}, token);
    const next = instance.complete(python, {name: "next"}, token);
    assert.deepEqual(await slow, []);
    assert.deepEqual(await next, [child.pid, "next"]);
    assert.equal(instance.child, child);
});

test("a second consecutive timeout restarts the process and keeps queued work", async t => {
    const {instance, log} = worker(t, 130);
    await instance.start(python);
    const child = instance.child;
    const reader = instance.reader;
    const hung = instance.complete(python, {duration: 10}, token);
    const second = instance.complete(python, {}, token);
    const next = instance.complete(python, {name: "latest"}, token);
    assert.deepEqual(await hung, []);
    assert.deepEqual(await second, []);
    assert.deepEqual(await next, [instance.child.pid, "latest"]);
    assert.notEqual(instance.child, child);
    assert.equal(reader.closed, true);
    assert.equal(log.filter(entry => entry.includes("timed out twice")).length, 1);
});

test("keeps the newest foreground request under load and removes stale work", async t => {
    const {instance} = worker(t, 650);
    await instance.start(python);
    const active = instance.complete(python, {duration: 0.24}, token);
    let stale = false;
    const first = instance.complete(python, {name: "stale"}, token, () => !stale);
    const other = instance.complete(python, {name: "other"}, token);
    const preview = instance.complete(python, {name: "preview", mode: "library-preview"}, token);
    await delay(20);
    stale = true;
    const newest = instance.complete(python, {name: "newest"}, token);
    assert.deepEqual(await first, []);
    assert.deepEqual(await newest, [instance.child.pid, "newest"]);
    assert.equal((await active)[0], instance.child.pid);
    assert.equal((await other)[1], "other");
    assert.equal((await preview)[1], "preview");
});

test("evicts the oldest queued request when all slots are occupied", async t => {
    const {instance} = worker(t, 650);
    await instance.start(python);
    const active = instance.complete(python, {duration: 0.20}, token);
    const queued = ["oldest", "keep1", "keep2", "latest"].map(name =>
        instance.complete(python, {name}, token));
    assert.deepEqual(await queued[0], []);
    assert.deepEqual((await Promise.all(queued.slice(1))).map(result => result[1]), ["keep1", "keep2", "latest"]);
    await active;
});

test("switches interpreters only between requests", async t => {
    const {instance} = worker(t, 650);
    await instance.start(python);
    const child = instance.child;
    const active = instance.complete(python, {duration: 0.1, name: "original"}, token);
    const alternative = process.env.DSNA_OTHER_PYTHON;
    if (!alternative || alternative === python) {
        assert.deepEqual(await active, [child.pid, "original"]);
        return t.skip("A second Python executable is needed.");
    }
    const next = instance.complete(alternative, {name: "next"}, token);
    assert.deepEqual(await active, [child.pid, "original"]);
    assert.deepEqual(await next, [instance.child.pid, "next"]);
    assert.notEqual(child.pid, instance.child.pid);
});
