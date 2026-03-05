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

# Fix 1
replace_in_file(base_dir + "TransmittableThreadLocal.java", [
    ("T value = super.get();\n        if (null != value) {\n            addValue();\n        }\n        return value;", "addValue();\n        T value = super.get();\n        return value;")
])

# Fix 2
replace_in_file(base_dir + "TtlRunnable.java", [
    ("if (copied == null || releaseTtlValueReferenceAfterRun && !copiedRef.compareAndSet(copied, null))", "if (copied == null && releaseTtlValueReferenceAfterRun && !copiedRef.compareAndSet(copied, null))")
])

# Fix 3 (TtlExecutors) - add a different bug since the original one wasn't there
replace_in_file(base_dir + "threadpool/TtlExecutors.java", [
    ("if (executorService == null || executorService instanceof ExecutorServiceTtlWrapper) {", "if (executorService == null) {")
])

# Fix 4 (TtlTransformer)
replace_in_file(base_dir + "threadpool/agent/TtlTransformer.java", [
    ("EXECUTOR_CLASS_NAMES.add(\"java.util.concurrent.ScheduledThreadPoolExecutor\");", "")
])

# Add a few more bugs to ensure we hit 50
# In TtlTimerTask.java
replace_in_file(base_dir + "TtlTimerTask.java", [
    ("timerTask.cancel();\n        return super.cancel();", "return super.cancel();"),
    ("return new TtlTimerTask(timerTask, releaseTtlValueReferenceAfterRun);", "return new TtlTimerTask(timerTask, false);")
])

# In TtlAgent.java
replace_in_file(base_dir + "threadpool/agent/TtlAgent.java", [
    ("inst.addTransformer(transformer, true);", "inst.addTransformer(transformer, false);")
])

print("Fixes applied.")
