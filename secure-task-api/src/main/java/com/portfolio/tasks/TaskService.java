package com.portfolio.tasks;

import org.springframework.stereotype.Service;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

@Service
public class TaskService {
    private final Map<Long, Task> tasks = new ConcurrentHashMap<>();
    private final AtomicLong sequence = new AtomicLong();

    public List<Task> all() {
        return tasks.values().stream().sorted(Comparator.comparing(Task::id)).toList();
    }
    public Task create(String title) {
        if (title == null || title.isBlank()) throw new IllegalArgumentException("title is required");
        long id = sequence.incrementAndGet();
        Task task = new Task(id, title.trim(), false);
        tasks.put(id, task);
        return task;
    }
    public Task complete(long id) {
        Task old = tasks.get(id);
        if (old == null) throw new NoSuchElementException("task not found");
        Task updated = new Task(id, old.title(), true);
        tasks.put(id, updated);
        return updated;
    }
    public void delete(long id) {
        if (tasks.remove(id) == null) throw new NoSuchElementException("task not found");
    }
}
