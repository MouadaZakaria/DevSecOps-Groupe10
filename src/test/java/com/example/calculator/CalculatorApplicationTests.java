package com.example.calculator;

import com.example.calculator.entites.Nombres;
import com.example.calculator.service.CalculService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.assertEquals;

@SpringBootTest
class CalculatorApplicationTests {

    @Autowired
    private CalculService calculService;

    @Test
    void contextLoads() {
    }

    @Test
    void testSommeEntiers() {
        Nombres n = new Nombres();
        n.setA(10);
        n.setB(15);
        assertEquals(25.0, calculService.somme(n), 0.0001);
    }

    @Test
    void testSommeDecimaux() {
        Nombres n = new Nombres();
        n.setA(2.5);
        n.setB(3.75);
        assertEquals(6.25, calculService.somme(n), 0.0001);
    }
}
