package com.portfolio.jobs;

import jakarta.persistence.*;
import jakarta.validation.constraints.NotBlank;

@Entity
public class ApplicationRecord {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @NotBlank private String company;
    @NotBlank private String role;
    private String status = "APPLIED";
    private String notes = "";

    protected ApplicationRecord() {}
    public ApplicationRecord(String company, String role, String status, String notes) {
        this.company = company; this.role = role;
        this.status = (status == null || status.isBlank()) ? "APPLIED" : status;
        this.notes = notes == null ? "" : notes;
    }
    public Long getId() { return id; }
    public String getCompany() { return company; }
    public String getRole() { return role; }
    public String getStatus() { return status; }
    public String getNotes() { return notes; }
    public void setStatus(String status) { this.status = status; }
    public void setNotes(String notes) { this.notes = notes; }
}
