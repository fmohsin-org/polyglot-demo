package com.example.demo;

import static org.junit.Assert.assertEquals;

import org.junit.Test;

public class AppTest {
    @Test
    public void parsesJson() throws Exception {
        assertEquals("demo", App.parseJson("{\"name\":\"demo\"}").get("name"));
    }
}
