#include "saat.h"

/*

Increasing the CPU frequency
1.Program the new number of wait states to the LATENCY bits in the FLASH_ACR
register
2.Check that the new number of wait states is taken into account to access the flash
memory by reading the FLASH_ACR register
3.Modify the CPU clock source by writing the SW bits in the RCC_CFGR register
4.If needed, modify the CPU clock prescaler by writing the HPRE bits in RCC_CFGR
5.Check that the new CPU clock source or/and the new CPU clock prescaler value is/are
taken into account by reading the clock source status (SWS bits) or/and the AHB
prescaler value (HPRE bits), respectively, in the RCC_CFGR register.

*/

volatile uint8_t delay_stat;

void clock_init(uint8_t PLLN, uint8_t PLLM, uint8_t PLLP, uint8_t PLLQ, uint8_t LATENCY){
	RCC->CR &= ~RCC_CR_PLLON;
	while (RCC->CR & RCC_CR_PLLRDY);
	RCC->PLLCFGR = 0x20000000;
	RCC->CFGR |= RCC_CFGR_PPRE1_DIV2;
	
	RCC->PLLCFGR |= (PLLQ << 24);
	RCC->PLLCFGR |= (PLLN << 6);
	RCC->PLLCFGR |= (((PLLP / 2) - 1) << 16);
	RCC->PLLCFGR |= PLLM;
	RCC->CR |= RCC_CR_PLLON;
	while (!(RCC->CR & RCC_CR_PLLRDY));
	//IMPORTANT//
	FLASH->ACR |= LATENCY;
	while ((FLASH->ACR & FLASH_ACR_LATENCY) != LATENCY);
	
	RCC->CFGR |= RCC_CFGR_SW_PLL;
	while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL);
	//END//
	RCC->CFGR |= RCC_CFGR_HPRE_DIV1;
    RCC->CFGR |= RCC_CFGR_PPRE2_DIV1;
}

void delay_init(void) {
	RCC->APB1ENR |= 1;
	NVIC_EnableIRQ(TIM2_IRQn);
	
	TIM2->SR = 0;
	TIM2->CR1 = 0;
	TIM2->DIER = 0;
	TIM2->PSC = 0;
	TIM2->ARR = 0;
}


void TIM2_IRQHandler(void) {
    if (TIM2->SR & TIM_SR_UIF) {
        TIM2->SR &= ~TIM_SR_UIF; 
        
        delay_stat = 0;
    }
}

void delay(uint32_t ms) {
	TIM2->CR1 = 0b0010000100000000;
	TIM2->DIER = 1;
	TIM2->PSC = 8399;
	TIM2->ARR = (uint32_t) ((ms * 10) - 1);
	
	delay_stat = 1;
	TIM2->CR1 |= 1;
	
	while(delay_stat);
	
	TIM2->CR1 &= ~1;
}






