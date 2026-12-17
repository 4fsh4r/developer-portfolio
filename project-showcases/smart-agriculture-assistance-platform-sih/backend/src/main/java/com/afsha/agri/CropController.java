package com.afsha.agri;
import jakarta.validation.Valid; import jakarta.validation.constraints.*;
import org.springframework.web.bind.annotation.*; import java.util.*;
@RestController @RequestMapping("/api") @CrossOrigin(origins="*")
public class CropController {
 public record SoilRequest(@NotBlank String soilType,@DecimalMin("0.0") @DecimalMax("14.0") double ph,@DecimalMin("0.0") double rainfallMm,@DecimalMin("0.0") double temperatureC,@DecimalMin("0.0") double nitrogen,@DecimalMin("0.0") double phosphorus,@DecimalMin("0.0") double potassium){}
 public record Crop(String name,String soil,double minRain,double maxRain,double minTemp,double maxTemp,String note){}
 private final List<Crop> crops=List.of(new Crop("Ragi","red",300,900,18,32,"Illustrative fit for red soils and moderate rainfall."),new Crop("Paddy","clay",900,2500,20,35,"Typically requires substantial water availability."),new Crop("Groundnut","sandy",400,1000,20,32,"Illustrative option for well-drained sandy soils."),new Crop("Maize","loamy",500,1200,18,32,"Illustrative option for loamy soils."),new Crop("Chickpea","black",250,650,15,30,"Illustrative dry-season option."));
 @PostMapping("/recommendations") public Map<String,Object> recommend(@Valid @RequestBody SoilRequest in){
  List<Map<String,Object>> ranked=new ArrayList<>();
  for(Crop c:crops){double score=0; if(in.soilType().toLowerCase(Locale.ROOT).contains(c.soil()))score+=40;
   double mid=(c.minRain()+c.maxRain())/2; score+=Math.max(0,30-Math.abs(in.rainfallMm()-mid)/Math.max(1,c.maxRain()-c.minRain())*30);
   double temp=(c.minTemp()+c.maxTemp())/2; score+=Math.max(0,20-Math.abs(in.temperatureC()-temp)*2); if(in.ph()>=5.5&&in.ph()<=7.5)score+=10;
   ranked.add(Map.of("crop",c.name(),"score",Math.round(score*10)/10.0,"explanation",c.note()));}
  ranked.sort((a,b)->Double.compare((double)b.get("score"),(double)a.get("score")));
  return Map.of("input",in,"recommendations",ranked,"method","Transparent rule-based demo score, not a validated agronomic model.","disclaimer","Verify with local agricultural officers and current district/season guidance.");
 }
 @GetMapping("/health") public Map<String,String> health(){return Map.of("status","ok","service","smart-agriculture-demo");}
}
