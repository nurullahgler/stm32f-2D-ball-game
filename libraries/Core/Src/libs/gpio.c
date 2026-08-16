#include "gpio.h"

/*
mode 1 = output
mode 0 = input
mode 2 = af
mode 3 = analog
*/

void gpioA_init(void) {
	RCC->AHB1ENR |= 1;
	GPIOA->MODER = 0xA8000000;
}

void pinDefA(uint8_t pin, uint8_t mode) {
	GPIOA->MODER &= ~(3 << (pin * 2));
	GPIOA->MODER |= (mode << (pin * 2));
}

void pinWriA(uint8_t pin, uint8_t value) {
	if (value == 1) {
		GPIOA->BSRR = (1 << pin);
	} else {
		GPIOA->BSRR = (1 << (pin + 16)); 
	}
}

int pinReaA(uint8_t pin) {
	return ((GPIOA->IDR >> pin) & 1);
}

//- - - - - - - - - - - - - - - - - - - - - - - - -//

void gpioB_init(void) {
	RCC->AHB1ENR |= (1 << 1);
	GPIOB->MODER = 0x00000280;
}

void pinDefB(uint8_t pin, uint8_t mode) {
	GPIOB->MODER &= ~(3 << (pin * 2));
	GPIOB->MODER |= (mode << (pin * 2));
}

void pinWriB(uint8_t pin, uint8_t value) {
	if (value == 1) {
		GPIOB->BSRR = (1 << pin);
	} else {
		GPIOB->BSRR = (1 << (pin + 16)); 
	}
}

int pinReaB(uint8_t pin) { /*simdilik okumada hata var*/
	return ((GPIOB->IDR >> pin) & 1);
}

//- - - - - - - - - - - - - - - - - - - - - - - - -//

void gpioC_init(void) {
	RCC->AHB1ENR |= (1 << 2);
	GPIOC->MODER = 0;
}

void pinDefC(uint8_t pin, uint8_t mode) {
	GPIOC->MODER &= ~(3 << (pin * 2));
	GPIOC->MODER |= (mode << (pin * 2));
}

void pinWriC(uint8_t pin, uint8_t value) {
	if (value == 1) {
		GPIOC->BSRR = (1 << pin);
	} else {
		GPIOC->BSRR = (1 << (pin + 16)); 
	}
}

int pinReaC(uint8_t pin) {
	return ((GPIOC->IDR >> pin) & 1);
}
