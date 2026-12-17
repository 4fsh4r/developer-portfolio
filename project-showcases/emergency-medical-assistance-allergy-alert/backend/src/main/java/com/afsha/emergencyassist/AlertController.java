package com.afsha.emergencyassist;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.CopyOnWriteArrayList;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "*")
public class AlertController {
  private final List<Map<String,Object>> alerts = new CopyOnWriteArrayList<>();
  public record AlertRequest(@NotBlank String name, @NotBlank String message, String allergy, String location, String gesture) {}
  @PostMapping("/alerts")
  @ResponseStatus(HttpStatus.CREATED)
  public Map<String,Object> create(@Valid @RequestBody AlertRequest request) {
    Map<String,Object> alert = new LinkedHashMap<>();
    alert.put("id", UUID.randomUUID().toString()); alert.put("createdAt", Instant.now().toString());
    alert.put("name", request.name()); alert.put("message", request.message());
    alert.put("allergy", Optional.ofNullable(request.allergy()).orElse("Not provided"));
    alert.put("location", Optional.ofNullable(request.location()).orElse("Not provided"));
    alert.put("gesture", Optional.ofNullable(request.gesture()).orElse("manual"));
    alert.put("status", "DEMO_ONLY_NOT_DISPATCHED");
    alerts.add(0, alert);
    return alert;
  }
  @GetMapping("/alerts") public List<Map<String,Object>> list() { return List.copyOf(alerts); }
  @GetMapping("/risk")
  public Map<String,Object> risk(@RequestParam(defaultValue="0") double pollen,
      @RequestParam(defaultValue="0") double aqi, @RequestParam(defaultValue="0") double sensitivity) {
    double score = Math.min(100, Math.max(0, pollen * 0.4 + aqi * 0.3 + sensitivity * 0.3));
    String level = score >= 70 ? "HIGH" : score >= 35 ? "MODERATE" : "LOW";
    return Map.of("score", Math.round(score*10.0)/10.0, "level", level,
      "message", "Illustrative score only; not medical advice or a diagnosis.");
  }
  @DeleteMapping("/alerts/{id}") @ResponseStatus(HttpStatus.NO_CONTENT)
  public void delete(@PathVariable String id) {
    boolean removed = alerts.removeIf(a -> id.equals(a.get("id")));
    if (!removed) throw new ResponseStatusException(HttpStatus.NOT_FOUND);
  }
}