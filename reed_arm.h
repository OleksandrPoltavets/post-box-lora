#pragma once
#include "esp_attr.h"

// Why the node went to sleep, kept in RTC slow memory: it survives deep sleep and reads
// false after a power-on. true = the reed was closed when the node slept (a letter or a
// hand held the flap open), so INVERT_WAKEUP armed the wake for the release, and that
// next reed wake must stay silent. false = the reed was open, so the next reed wake is
// the flap moving, and it sends `flap` even if the flap is already shut again by the
// time the node has booted.
static RTC_DATA_ATTR bool reed_held_at_sleep = false;
