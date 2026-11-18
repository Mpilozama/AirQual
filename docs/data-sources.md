# Data sources and limits

## Air quality
| Source | What it gives | Type | Units |
|---|---|---|---|
| Open-Meteo (CAMS) | PM2.5 and ozone estimates for any coordinates | Model, coarse grid | µg/m³ |
| AirQo | Readings from its African low-cost sensor network (21 sites in South Africa) | Ground measurement | µg/m³ |
| OpenAQ | Aggregates monitors from several providers (272 South African locations) | Ground measurement | µg/m³ |
| WAQI | Nearest-station reading | Ground measurement | AQI (index, not µg/m³) |

## Definitions
- **Active monitor:** reported data to OpenAQ in the last 30 days.
- **Covered city:** an active PM2.5 monitor within 15 km of the geocoded city centre. 15 to 50 km is "distant". Beyond 50 km is "uncovered".
- **Uncovered** means uncovered by the networks above, not "nobody measures".

## Known limits
- Model values cannot see neighbourhoods; they are not evidence of inequality.
- One reading is a snapshot. Comparisons need weeks of data.
- AirQo sensors are low-cost; OpenAQ reference monitors are not directly comparable without calibration.
- The OpenAQ provider named "South Africa" is believed to be the government network. TODO: confirm and cite.
- Neighbourhood income labels: TODO: cite source (see SAIMD below).

## Socio-economic data (planned)
- South African Index of Multiple Deprivation (SAIMD): ward-level 2011; municipality-level 2022.