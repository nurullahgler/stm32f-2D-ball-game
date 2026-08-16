#ifndef SERIAL_H
#define SERIAL_H

#include "gpio.h"
#include "../../Drivers/CMSIS/Device/ST/STM32F4xx/Include/stm32f4xx.h"

void uart1_init(uint32_t fck ,uint16_t baud);
void uart1_send(uint8_t datum);
void uart1_print(char *data, uint8_t net);
uint8_t uart1_get(void);
char *uart1_get_until(char son);

void uart6_init(uint32_t fck ,uint16_t baud);
void uart6_send(uint8_t datum);
void uart6_print(char *data, uint8_t net);
uint8_t uart6_get(void);
char *uart6_get_until(char son);

#endif