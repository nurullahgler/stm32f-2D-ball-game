#include "serial.h"

uint8_t veri;

void uart1_init(uint32_t fck ,uint16_t baud) {
    veri = 0;
    RCC->CFGR &= ~RCC_CFGR_PPRE2;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    double usartdiv = (double)fck / (16.0 * baud);
    
    gpioA_init();
    pinDefA(9, 2);  // PA9 Alternatif Fonksiyon (TX)
    pinDefA(10, 2); // PA10 Alternatif Fonksiyon (RX)
    
    GPIOA->AFR[1] &= ~((0xF << 4) | (0xF << 8));
    GPIOA->AFR[1] |= (7 << 4);  // PA9 için AF7 (USART1_TX)
    GPIOA->AFR[1] |= (7 << 8);  // PA10 için AF7 (USART1_RX)
    
    USART1->BRR = 0;
    USART1->BRR |= ((uint32_t) usartdiv << 4);  // Baudrate ayarı
    USART1->BRR |= (uint8_t) ((usartdiv - ((uint32_t) usartdiv)) * 16);
    
    USART1->CR1 = 0;
    USART1->CR2 = 0;
    
    USART1->CR1 |= USART_CR1_UE;

    USART1->CR1 |= USART_CR1_TE;
    USART1->CR1 |= USART_CR1_RE;
}

void uart1_send(uint8_t datum) {
    while(!(USART1->SR & 0b10000000));
    USART1->DR = datum;
}

void uart1_print(char *data, uint8_t net) {
    int i = 0;
    while(data[i]) {
        uart1_send((uint8_t) data[i]);
        i++;
    }
    if (net == 1)
        while(!(USART1->SR & USART_SR_TC));
}

uint8_t uart1_get(void) {
    while(!(USART1->SR & USART_SR_RXNE));

    return USART1->DR;
}

char *uart1_get_until(char son) {
    int b = 0;
    char c = '\0';
    static char temp[32];
    for (int i = 0; i < 31; i++) {
        temp[i] = '\0';
    }
    int j = 0;

    for (j = 0; j < 31; j++) {
        if (b == 1) {
            temp[j] = '\0';
            continue;
        } else {
            c = uart1_get();

            if (c == son) {
                b = 1;
                temp[j] = 0xd;
                continue;
            }

            temp[j] = c;
        }
    }

    temp[j] = '\0';
    b = 0;

    return temp;
}

/*------------------------------------------------------*/

void uart6_init(uint32_t fck ,uint16_t baud) {
    veri = 0;
    RCC->CFGR &= ~RCC_CFGR_PPRE2;
    RCC->APB2ENR |= RCC_APB2ENR_USART6EN;

    double usartdiv = (double)fck / (16.0 * baud);
    
    pinDefA(11, 2);  // PA11 Alternatif Fonksiyon (TX)
    pinDefA(12, 2); // PA12 Alternatif Fonksiyon (RX)
    
    GPIOA->AFR[1] &= ~((0xF << 12) | (0xF << 16));
    GPIOA->AFR[1] |= (8 << 12);  // PA11 için AF8 (USART6_TX)
    GPIOA->AFR[1] |= (8 << 16);  // PA12 için AF8 (USART6_RX)

    USART6->BRR = 0;
    USART6->BRR |= ((uint32_t) usartdiv << 4);  // Baudrate ayarı
    USART6->BRR |= (uint8_t) ((usartdiv - ((uint32_t) usartdiv)) * 16);
    
    USART6->CR1 = 0;
    USART6->CR2 = 0;

    USART6->CR1 |= USART_CR1_UE;

    USART6->CR1 |= USART_CR1_RE;
    USART6->CR1 |= USART_CR1_TE;
}

void uart6_send(uint8_t datum) {
    while(!(USART6->SR & 0b10000000));
    USART6->DR = datum;
}

void uart6_print(char *data, uint8_t net) {
    int i = 0;
    while(data[i]) {
        uart6_send((uint8_t) data[i]);
        i++;
    }
    if (net == 1)
        while(!(USART6->SR & USART_SR_TC));
}

uint8_t uart6_get(void) {
    while(!(USART6->SR & 0b100000));

    return USART6->DR;
}

char *uart6_get_until(char son)
{
    static char temp[16];
    for (int i = 0; i < 15; i++) {
        temp[i] = 0;
    }
    int j = 0;

    for (j = 0; j < 15; j++) {
        char c = uart6_get();

        if (c == son)
            break;

        temp[j] = c;
    }

    temp[j] = '\0';

    return temp;
}