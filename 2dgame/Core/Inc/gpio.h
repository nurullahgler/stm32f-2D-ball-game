#ifndef GPIO_H
#define GPIO_H

#include "../../Drivers/CMSIS/Device/ST/STM32F4xx/Include/stm32f4xx.h"

void gpioA_init(void);
void pinDefA(uint8_t pin, uint8_t mode);
void pinWriA(uint8_t pin, uint8_t value);
int pinReaA(uint8_t pin);

void gpioB_init(void);
void pinDefB(uint8_t pin, uint8_t mode);
void pinWriB(uint8_t pin, uint8_t value);
int pinReaB(uint8_t pin);

void gpioC_init(void);
void pinDefC(uint8_t pin, uint8_t mode);
void pinWriC(uint8_t pin, uint8_t value);
int pinReaC(uint8_t pin);

#endif
