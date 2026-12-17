package com.portfolio.jobs;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/applications")
public class ApplicationController {
    private final ApplicationRepository repository;
    public ApplicationController(ApplicationRepository repository) { this.repository = repository; }

    @GetMapping public List<ApplicationRecord> all() { return repository.findAll(); }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ApplicationRecord create(@RequestBody Map<String, String> body) {
        String company = body.getOrDefault("company", "").trim();
        String role = body.getOrDefault("role", "").trim();
        if (company.isEmpty() || role.isEmpty())
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "company and role are required");
        return repository.save(new ApplicationRecord(company, role, body.get("status"), body.get("notes")));
    }

    @PatchMapping("/{id}")
    public ApplicationRecord update(@PathVariable Long id, @RequestBody Map<String, String> body) {
        ApplicationRecord record = repository.findById(id)
            .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "application not found"));
        if (body.containsKey("status")) record.setStatus(body.get("status"));
        if (body.containsKey("notes")) record.setNotes(body.get("notes"));
        return repository.save(record);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        if (!repository.existsById(id)) throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        repository.deleteById(id);
    }
}
