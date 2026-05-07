package com.example.demo;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/assets")
public class AssetController {

    @GetMapping("/list")
    public String listAssets() {
        return "ok";
    }

    @PostMapping("/create")
    public String createAsset() {
        return "created";
    }
}
