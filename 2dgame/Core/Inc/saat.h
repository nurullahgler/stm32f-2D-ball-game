#ifndef SAAT_H
#define SAAT_H

#include "../../Drivers/CMSIS/Device/ST/STM32F4xx/Include/stm32f4xx.h"

void clock_init(uint8_t PLLN, uint8_t PLLM, uint8_t PLLP, uint8_t PLLQ, uint8_t LATENCY);
void delay(uint32_t ms);
void delay_init(void);

#endif /* SAAT_H */
