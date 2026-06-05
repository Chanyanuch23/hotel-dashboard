# PowerBI_Data — Star Schema Guide

## Files
| File | Type | Grain | PK |
|------|------|-------|----|
| fact_booking_detail.csv   | Fact | 1 row = 1 room-night | booking_id + stay_date |
| fact_booking_summary.csv  | Fact | 1 row = 1 booking | booking_id |
| fact_room_inventory.csv   | Fact | 1 row = 1 hotel × 1 month | hotel_code + relative_date |
| dim_date.csv              | Dim  | 1 row = 1 date (2023-2027) | date |
| dim_hotel.csv             | Dim  | 1 row = 1 hotel | hotel_code |
| dim_country.csv           | Dim  | 1 row = 1 country | country_code |
| dim_status.csv            | Dim  | 1 row = 1 status | staystatus |
| dim_channel.csv           | Dim  | 1 row = 1 channel | booking_channel |

## Relationships (Power BI)
fact_booking_detail[hotel_code]      → dim_hotel[hotel_code]
fact_booking_detail[stay_date]       → dim_date[date]           *active*
fact_booking_detail[arrival_date]    → dim_date[date]           inactive (use USERELATIONSHIP)
fact_booking_detail[departure_date]  → dim_date[date]           inactive
fact_booking_detail[book_date]       → dim_date[date]           inactive
fact_booking_detail[guestcountry]    → dim_country[country_code]
fact_booking_detail[staystatus]      → dim_status[staystatus]
fact_booking_detail[booking_channel] → dim_channel[booking_channel]
fact_booking_summary[hotel_code]     → dim_hotel[hotel_code]
fact_booking_summary[arrival_date]   → dim_date[date]           *active*
fact_booking_summary[guestcountry]   → dim_country[country_code]
fact_room_inventory[hotel_code]      → dim_hotel[hotel_code]
fact_room_inventory[relative_date]   → dim_date[date]

## Key DAX Measures (แนะนำ)
Total Room Revenue   = SUM(fact_booking_detail[rrev_local])
Total Revenue        = SUM(fact_booking_detail[trev_local])
Total RNs            = SUM(fact_booking_detail[rns])
Room Available       = SUM(fact_room_inventory[room_available])
Occupancy Rate       = DIVIDE([Total RNs], [Room Available])
ADR                  = DIVIDE([Total Room Revenue], [Total RNs])
RevPAR               = DIVIDE([Total Room Revenue], [Room Available])
Cancellation Rate    = DIVIDE(CALCULATE(COUNTROWS(fact_booking_summary), fact_booking_summary[is_cancelled]=TRUE()), COUNTROWS(fact_booking_summary))
Avg LOS              = AVERAGE(fact_booking_summary[length_of_stay])
Avg Lead Time        = AVERAGE(fact_booking_summary[lead_time_days])

## Notes
- Revenue คือสกุลเงินท้องถิ่น (AED/OMR/QAR) ยังไม่ได้แปลง FX
- ใช้ fact_booking_detail สำหรับ Occupancy และ daily trend
- ใช้ fact_booking_summary สำหรับ Cancellation Rate, LOS, Lead Time
- staystatus = CHECKED OUT เท่านั้นที่ใช้คำนวณ Revenue จริง
