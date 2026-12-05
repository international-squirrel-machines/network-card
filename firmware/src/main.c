/*
 * ISM Network Card firmware — GPIO SPI bring-up for W5500.
 * Module pad N → GP(N-2) for pads 2..13 (ISM convention).
 */
#include "pico/stdlib.h"
#include "hardware/gpio.h"
#include "tusb.h"

#define PIN_EXP_SCK   0
#define PIN_EXP_MOSI  1
#define PIN_EXP_MISO  2
#define PIN_EXP_CS    3
#define PIN_ETH_SCLK  4  /* pad 6 */
#define PIN_ETH_MOSI  5  /* pad 7 */
#define PIN_ETH_MISO  6  /* pad 8 */
#define PIN_ETH_CS    7  /* pad 9 */
#define PIN_ETH_INT   10 /* pad 12 */
#define PIN_ETH_RST   11 /* pad 13 */
#define PIN_LED       17 /* pad 19 */

#define W5500_PHYCFGR 0x002e
#define W5500_VERSIONR 0x0039
#define W5500_VERSION 0x04
#define W5500_PHY_LINK 0x01

void tud_hid_report_complete_cb(uint8_t i, uint8_t const *r, uint16_t n) {
  (void)i; (void)r; (void)n;
}
uint16_t tud_hid_get_report_cb(uint8_t i, uint8_t id, hid_report_type_t t, uint8_t *b, uint16_t n) {
  (void)i; (void)id; (void)t; (void)b; (void)n; return 0;
}
void tud_hid_set_report_cb(uint8_t i, uint8_t id, hid_report_type_t t, uint8_t const *b, uint16_t n) {
  (void)i; (void)id; (void)t; (void)b; (void)n;
}

static void output_init(uint pin, bool level) {
  gpio_init(pin);
  gpio_put(pin, level);
  gpio_set_dir(pin, GPIO_OUT);
}

static uint8_t spi_transfer(uint8_t tx) {
  uint8_t rx = 0;
  for (uint8_t mask = 0x80; mask != 0; mask >>= 1) {
    gpio_put(PIN_ETH_MOSI, (tx & mask) != 0);
    busy_wait_us_32(1);
    gpio_put(PIN_ETH_SCLK, 1);
    busy_wait_us_32(1);
    rx = (uint8_t)((rx << 1) | gpio_get(PIN_ETH_MISO));
    gpio_put(PIN_ETH_SCLK, 0);
  }
  return rx;
}

static uint8_t w5500_read_common(uint16_t address) {
  gpio_put(PIN_ETH_CS, 0);
  spi_transfer((uint8_t)(address >> 8));
  spi_transfer((uint8_t)address);
  spi_transfer(0x00);  /* Common register block, read, variable length. */
  uint8_t value = spi_transfer(0x00);
  gpio_put(PIN_ETH_CS, 1);
  return value;
}

static void w5500_reset(void) {
  gpio_put(PIN_ETH_RST, 0);
  sleep_ms(2);
  gpio_put(PIN_ETH_RST, 1);
  sleep_ms(2);
}

int main(void) {
  output_init(PIN_LED, false);

  /* Leave the unfinished host interface high impedance. */
  gpio_init(PIN_EXP_SCK);
  gpio_disable_pulls(PIN_EXP_SCK);
  gpio_init(PIN_EXP_MOSI);
  gpio_disable_pulls(PIN_EXP_MOSI);
  gpio_init(PIN_EXP_MISO);
  gpio_disable_pulls(PIN_EXP_MISO);
  gpio_init(PIN_EXP_CS);
  gpio_disable_pulls(PIN_EXP_CS);

  /* The board nets on GP4–GP7 do not match the SPI0 pin functions. */
  output_init(PIN_ETH_CS, true);
  output_init(PIN_ETH_SCLK, false);
  output_init(PIN_ETH_MOSI, false);
  gpio_init(PIN_ETH_MISO);
  output_init(PIN_ETH_RST, true);
  gpio_init(PIN_ETH_INT);
  gpio_pull_up(PIN_ETH_INT);

  w5500_reset();
  bool detected = w5500_read_common(W5500_VERSIONR) == W5500_VERSION;
  tusb_init();

  absolute_time_t next = get_absolute_time();
  bool on = false;
  while (true) {
    tud_task();
    if (time_reached(next)) {
      bool linked = detected && (w5500_read_common(W5500_PHYCFGR) & W5500_PHY_LINK);
      on = linked || !on;
      gpio_put(PIN_LED, on);
      next = make_timeout_time_ms(detected ? 400 : 100);
    }
  }
}
