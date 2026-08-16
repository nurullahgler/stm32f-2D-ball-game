# stm32f4-2D-ball-game
Just a simple ball-kicking game made with my own libraries.

Get two potentiometers or joysticks and connect their analog outputs to ADC1_IN1 and ADC1_IN2. In my case (STM32F411), these pins were PA1 and PA2, so I wrote the code based on this pin configuration. You'll need to adjust the pin configuration for your own STM32 chip. Go check the datasheet (the "Pin Description" table) to find the appropriate pins. Then change them in `Core/Src/main.c` at lines 17:13-14 and 18:13-14 (Line:Column).

You'll also need a UART receiver to get the analog data in this project. Connect USART1_TX (probably PA9 for the F4 series) to your UART receiver's RX pin, and connect the UART receiver's GND to your system's ground.

First, plug in the STM32, then the UART receiver, and lastly run the program (a.py).

!!! BE COMPLETELY SURE THAT YOU ARE USING THE `/Device` FOLDER CREATED FOR YOUR CHIP !!! (You can generate it using STM32CubeMX.)
If you are using an STM32F411 you can directly use this project.

Uploading through ST-Link
To upload the program using ST-Link, run the following commands in the terminal while you're in the project root directory:
`make`
`openocd -f interface/stlink.cfg -f target/stm32f4x.cfg -c "program build/2dgame.elf verify reset exit"`
