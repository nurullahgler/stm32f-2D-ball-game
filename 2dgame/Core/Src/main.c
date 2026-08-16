#include "main.h"

uint16_t datadc;
char gonderilcekdata[5];

void general_init(void) {
    clock_init(84, 8, 2, 4, 2); // setting pll
    delay_init();
    delay(500);

    gpioC_init();
    pinDefC(13, 1);
    pinWriC(13, 1);

    uart1_init(84000000, 9600);

    pinDefA(1, 3);
    pinDefA(2, 3);
    
    // ADC1
    RCC->APB2ENR |= RCC_APB2ENR_ADC1EN;
    ADC1->CR1 = 0;
    ADC1->CR2 = 0;
    ADC1->SQR1 = 0;

    // ADC1_IN1
    ADC1->SMPR2 |= ADC_SMPR2_SMP1_Msk;

    // ADC1_IN2
    ADC1->SMPR2 |= ADC_SMPR2_SMP2_Msk;

    ADC1_COMMON->CCR = 0;
    ADC1_COMMON->CCR |=  ADC_CCR_ADCPRE_0; // ADCCLK = 84 / 4 = 21 is ok

    // Enable ADC
    ADC1->CR2 |= ADC_CR2_ADON;
    delay(1000);
    for (int i = 0; i < 5; i++) {
        gonderilcekdata[i] = 0;
    }
    gonderilcekdata[0] = 0xAA;
}

void general_loop(void) {
    // ADC1_IN1
    ADC1->SQR3 = 1;

    ADC1->CR2 |= ADC_CR2_SWSTART;
    while(!(ADC1->SR & ADC_SR_EOC));
    datadc = (uint16_t)(ADC1->DR & 0x0FFF);

    gonderilcekdata[1] = (char)(datadc & 0xFF);
    gonderilcekdata[2] = (char)((datadc >> 8) & 0xFF);

    datadc = 0;
    // ADC1_IN1
    ADC1->SQR3 = 2;

    ADC1->CR2 |= ADC_CR2_SWSTART;
    while(!(ADC1->SR & ADC_SR_EOC));
    datadc = (uint16_t)(ADC1->DR & 0x0FFF);

    gonderilcekdata[3] = (char)(datadc & 0xFF);
    gonderilcekdata[4] = (char)((datadc >> 8) & 0xFF);

    datadc = 0;

    //uart1_print(gonderilcekdata, 1);
    for (int i = 0; i < 5; i++) {
        uart1_send(gonderilcekdata[i]);
    }

    delay(200);
}

int main(void) {
    general_init();
    pinWriC(13, 0);

    for(;;) {
        general_loop();
    }
}
