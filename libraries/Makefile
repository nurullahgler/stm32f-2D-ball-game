##########################################################################
# STM32F411xE — Bare-metal Makefile
# Proje kökünden çalıştır: make / make flash / make clean
##########################################################################

TARGET    = libraries
BUILD_DIR = build

######################################
# Toolchain
######################################
PREFIX   = arm-none-eabi-
CC       = $(PREFIX)gcc
AS       = $(PREFIX)gcc -x assembler-with-cpp
OBJCOPY  = $(PREFIX)objcopy
SIZE     = $(PREFIX)size
GDB      = $(PREFIX)gdb

######################################
# MCU — Cortex-M4F, hard FPU
######################################
MCU = -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard

######################################
# Kaynak dosyaları
######################################
C_SOURCES = \
  Core/Src/main.c                \
  Core/Src/libs/saat.c		 \
  Core/Src/libs/gpio.c		 \
  Core/Src/libs/serial.c		 \
  Core/Src/libs/stm32f4xx_it.c        \
  Core/Src/libs/system_stm32f4xx.c

AS_SOURCES = startup_stm32f411xe.s

######################################
# Include yolları
######################################
C_INCLUDES = \
  -ICore/Inc \
  -IDrivers/CMSIS/Device/ST/STM32F4xx/Include \
  -IDrivers/CMSIS/Include

######################################
# Tanımlar
######################################
C_DEFS = -DSTM32F411xE

######################################
# Flags
######################################
CFLAGS  = $(MCU) $(C_DEFS) $(C_INCLUDES)
CFLAGS += -std=c11 -Wall -Wextra
CFLAGS += -ffunction-sections -fdata-sections -fno-common
CFLAGS += -g3 -O0         # debug; release için -O2
CFLAGS += -MMD -MP        # otomatik bağımlılık takibi

ASFLAGS = $(MCU) -g3

LDFLAGS  = $(MCU)
LDFLAGS += -TSTM32F411XX_FLASH.ld
LDFLAGS += -Wl,--gc-sections
LDFLAGS += -Wl,-Map=$(BUILD_DIR)/$(TARGET).map,--cref
LDFLAGS += --specs=nosys.specs --specs=nano.specs
LDFLAGS += -lc -lm

######################################
# Object'ler — hepsi düz build/ içine
######################################
OBJECTS  = $(addprefix $(BUILD_DIR)/,$(notdir $(C_SOURCES:.c=.o)))
OBJECTS += $(addprefix $(BUILD_DIR)/,$(notdir $(AS_SOURCES:.s=.o)))

vpath %.c $(sort $(dir $(C_SOURCES)))
vpath %.s $(sort $(dir $(AS_SOURCES)))

######################################
# Hedefler
######################################
.PHONY: all clean flash size dis gdb openocd

all: $(BUILD_DIR)/$(TARGET).elf $(BUILD_DIR)/$(TARGET).hex $(BUILD_DIR)/$(TARGET).bin size

$(BUILD_DIR)/%.o: %.c Makefile | $(BUILD_DIR)
	@echo "[CC]  $<"
	$(CC) -c $(CFLAGS) $< -o $@

$(BUILD_DIR)/%.o: %.s Makefile | $(BUILD_DIR)
	@echo "[AS]  $<"
	$(AS) -c $(ASFLAGS) $< -o $@

$(BUILD_DIR)/$(TARGET).elf: $(OBJECTS) | $(BUILD_DIR)
	@echo "[LD]  $@"
	$(CC) $(OBJECTS) $(LDFLAGS) -o $@

$(BUILD_DIR)/$(TARGET).hex: $(BUILD_DIR)/$(TARGET).elf
	$(OBJCOPY) -O ihex $< $@

$(BUILD_DIR)/$(TARGET).bin: $(BUILD_DIR)/$(TARGET).elf
	$(OBJCOPY) -O binary -S $< $@

$(BUILD_DIR):
	mkdir -p $@

size: $(BUILD_DIR)/$(TARGET).elf
	@echo ""
	$(SIZE) --format=berkeley $<

dis: $(BUILD_DIR)/$(TARGET).elf
	$(PREFIX)objdump -d -S $< | less

flash: $(BUILD_DIR)/$(TARGET).bin
	openocd \
		-f interface/stlink.cfg \
		-f target/stm32f4x.cfg \
		-c "program $(BUILD_DIR)/$(TARGET).bin verify reset exit 0x08000000"

openocd:
	openocd -f interface/stlink.cfg -f target/stm32f4x.cfg

gdb: $(BUILD_DIR)/$(TARGET).elf
	$(GDB) -ex "target remote :3333" -ex "monitor reset halt" $<

clean:
	rm -rf $(BUILD_DIR)

-include $(wildcard $(BUILD_DIR)/*.d)
