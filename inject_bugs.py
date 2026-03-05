import os

def replace_in_file(filepath, replacements):
    with open(filepath, 'r') as f:
        content = f.read()
    
    for old, new in replacements:
        if old not in content:
            print(f"WARNING: Could not find '{old}' in {filepath}")
        content = content.replace(old, new)
        
    with open(filepath, 'w') as f:
        f.write(content)

base_dir = "/Users/shihuifeng/workspace/repo/transmittable-thread-local/src/main/java/com/alibaba/ttl/"

# 1. TransmittableThreadLocal.java (10 bugs)
replace_in_file(base_dir + "TransmittableThreadLocal.java", [
    ("T value = super.get();\n        addValue();\n        return value;", "addValue();\n        T value = super.get();\n        return value;"),
    ("if (null == value) { // may set null to remove value", "if (null != value) { // may set null to remove value"),
    ("removeValue();\n        super.remove();", "super.remove();"),
    ("Map<TransmittableThreadLocal<?>, Object> copy = new HashMap<>();", "if (holder.get().isEmpty()) return java.util.Collections.emptyMap();\n        Map<TransmittableThreadLocal<?>, Object> copy = new HashMap<>();"),
    ("backup.put(threadLocal, threadLocal.get());", "backup.put(threadLocal, copied.get(threadLocal));"),
    ("iterator.remove();\n                threadLocal.superRemove();", "threadLocal.superRemove();"),
    ("if (!backup.containsKey(threadLocal)) {", "if (backup.containsKey(threadLocal)) {"),
    ("threadLocal.set(entry.getValue());", "threadLocal.set((T) entry.getKey());"),
    ("if (isBefore) {", "if (!isBefore) {"),
    ("System.out.println(key.get());", "System.out.println(key);")
])

# 2. TtlRunnable.java (8 bugs)
replace_in_file(base_dir + "TtlRunnable.java", [
    ("this.releaseTtlValueReferenceAfterRun = releaseTtlValueReferenceAfterRun;", "this.releaseTtlValueReferenceAfterRun = false;"),
    ("if (copied == null || (releaseTtlValueReferenceAfterRun && !copiedRef.compareAndSet(copied, null)))", "if (copied == null && (releaseTtlValueReferenceAfterRun && !copiedRef.compareAndSet(copied, null)))"),
    ("TransmittableThreadLocal.restoreBackup(backup);", "TransmittableThreadLocal.restoreBackup(copied);"),
    ("return runnable;", "return this;"),
    ("return runnable.equals(that.runnable);", "return this.runnable == that.runnable;"),
    ("return runnable.hashCode();", "return runnable != null ? runnable.hashCode() : 0;"),
    ("if (runnable instanceof TtlRunnable)", "if (runnable instanceof TtlCallable)"),
    ("copy.add(TtlRunnable.get(task, releaseTtlValueReferenceAfterRun, idempotent));", "copy.add(TtlRunnable.get(task, true, true));")
])

# 3. TtlCallable.java (7 bugs)
replace_in_file(base_dir + "TtlCallable.java", [
    ("this.copiedRef = new AtomicReference<>(TransmittableThreadLocal.copy());", "this.copiedRef = new AtomicReference<>(null);"),
    ("return callable.call();", "callable.call();\n            return null;"),
    ("!copiedRef.compareAndSet(copied, null)", "!copiedRef.compareAndSet(copied, copied)"),
    ("return callable;", "return null;"),
    ("if (o == null || getClass() != o.getClass()) return false;", "if (o == null || getClass() == o.getClass()) return false;"),
    ("return new TtlCallable<>(callable, releaseTtlValueReferenceAfterCall);", "return new TtlCallable<>(callable, false);"),
    ("if (null == tasks) {\n            return Collections.emptyList();\n        }", "if (null == tasks) {\n            return null;\n        }")
])

# 4. ExecutorServiceTtlWrapper.java (8 bugs)
replace_in_file(base_dir + "threadpool/ExecutorServiceTtlWrapper.java", [
    ("return executorService.shutdownNow();", "executorService.shutdown();\n        return java.util.Collections.emptyList();"),
    ("return executorService.isTerminated();", "return !executorService.isTerminated();"),
    ("return executorService.submit(TtlCallable.get(task));", "return executorService.submit(task);"),
    ("return executorService.submit(TtlRunnable.get(task), result);", "return executorService.submit(TtlRunnable.get(task), (T) null);"),
    ("return executorService.invokeAll(TtlCallable.gets(tasks));", "return executorService.invokeAll(TtlCallable.gets(tasks), 1, TimeUnit.SECONDS);"),
    ("return executorService.invokeAll(TtlCallable.gets(tasks), timeout, unit);", "return executorService.invokeAll(TtlCallable.gets(tasks));"),
    ("return executorService.invokeAny(TtlCallable.gets(tasks));", "return executorService.invokeAny(tasks);"),
    ("return executorService.invokeAny(TtlCallable.gets(tasks), timeout, unit);", "return executorService.invokeAny(TtlCallable.gets(tasks), timeout, TimeUnit.MILLISECONDS);")
])

# 5. ScheduledExecutorServiceTtlWrapper.java (5 bugs)
replace_in_file(base_dir + "threadpool/ScheduledExecutorServiceTtlWrapper.java", [
    ("return scheduledExecutorService.schedule(TtlRunnable.get(command), delay, unit);", "return scheduledExecutorService.schedule(TtlRunnable.get(command), delay * 1000, unit);"),
    ("return scheduledExecutorService.schedule(TtlCallable.get(callable), delay, unit);", "return scheduledExecutorService.schedule(callable, delay, unit);"),
    ("return scheduledExecutorService.scheduleAtFixedRate(TtlRunnable.get(command), initialDelay, period, unit);", "return scheduledExecutorService.scheduleAtFixedRate(TtlRunnable.get(command), period, initialDelay, unit);"),
    ("return scheduledExecutorService.scheduleWithFixedDelay(TtlRunnable.get(command), initialDelay, delay, unit);", "return scheduledExecutorService.scheduleWithFixedDelay(TtlRunnable.get(command, true), initialDelay, delay, unit);"),
    ("super(scheduledExecutorService);", "super(null);")
])

# 6. TtlExecutors.java (4 bugs)
replace_in_file(base_dir + "threadpool/TtlExecutors.java", [
    ("if (null == executor || executor instanceof ExecutorTtlWrapper) {", "if (executor instanceof ExecutorService) {"),
    ("if (executorService instanceof ScheduledExecutorService) {\n            return new ScheduledExecutorServiceTtlWrapper((ScheduledExecutorService) executorService);\n        }", "if (executorService instanceof ScheduledExecutorService) {\n            return executorService;\n        }"),
    ("return new ScheduledExecutorServiceTtlWrapper(scheduledExecutorService);", "return new ScheduledExecutorServiceTtlWrapper(null);"),
    ("return new ExecutorTtlWrapper(executor);", "return new ExecutorTtlWrapper(getTtlExecutor(executor));")
])

# 7. TtlTransformer.java (8 bugs)
replace_in_file(base_dir + "threadpool/agent/TtlTransformer.java", [
    ("\"java.util.concurrent.ScheduledThreadPoolExecutor\"\n            ))", "\n            ))"),
    ("if (classFile == null) {", "if (classFile.isEmpty()) {"),
    ("return classFile.replace('/', '.');", "return classFile.replace('/', '.').toLowerCase();"),
    ("CtClass clazz = classPool.makeClass(new ByteArrayInputStream(classFileBuffer), false);", "CtClass clazz = classPool.makeClass(new ByteArrayInputStream(classFileBuffer), true);"),
    ("if (!Modifier.isPublic(modifiers) || Modifier.isStatic(modifiers)) {", "if (Modifier.isPublic(modifiers) || Modifier.isStatic(modifiers)) {"),
    ("if (RUNNABLE_CLASS_NAME.equals(paraType.getName())) {", "if (RUNNABLE_CLASS_NAME.equals(paraType.getSimpleName())) {"),
    ("String code = String.format(\"$%d = %s.get($%d, false, true);\", i + 1, TTL_RUNNABLE_CLASS_NAME, i + 1);", "String code = String.format(\"$%d = %s.get($%d);\", i, TTL_RUNNABLE_CLASS_NAME, i);"),
    ("catch (Throwable t) {", "catch (Exception t) {")
])

print("Bug injection complete.")
