#include <stdint.h>
#include <stdbool.h>
static const uint8_t rank_graha[9]={7,8,6,2,0,1,5,4,3};
static inline unsigned canonical_graha_0(uint32_t x) { return x<9u && ((uint32_t)(x - 4u) <= 1u); }
static inline unsigned reordered_graha_0(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 0u) <= 1u); }
static inline unsigned canonical_graha_1(uint32_t x) { return x<9u && ((UINT32_C(453) >> x) & 1u); }
static inline unsigned reordered_graha_1(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 3u) <= 4u); }
static inline unsigned canonical_graha_2(uint32_t x) { return x<9u && ((uint32_t)(x - 1u) <= 0u); }
static inline unsigned reordered_graha_2(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 8u) <= 0u); }
static inline unsigned canonical_graha_3(uint32_t x) { return x<9u && ((uint32_t)(x - 3u) <= 0u); }
static inline unsigned reordered_graha_3(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 2u) <= 0u); }
static inline unsigned canonical_graha_4(uint32_t x) { return x<9u && ((uint32_t)(x - 0u) <= 8u); }
static inline unsigned reordered_graha_4(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 0u) <= 8u); }
static inline unsigned canonical_graha_5(uint32_t x) { return x<9u && ((UINT32_C(197) >> x) & 1u); }
static inline unsigned reordered_graha_5(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 4u) <= 3u); }
static inline unsigned canonical_graha_6(uint32_t x) { return x<9u && ((uint32_t)(x - 3u) <= 2u); }
static inline unsigned reordered_graha_6(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 0u) <= 2u); }
static inline unsigned canonical_graha_7(uint32_t x) { return x<9u && ((UINT32_C(461) >> x) & 1u); }
static inline unsigned reordered_graha_7(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 2u) <= 5u); }
static inline unsigned canonical_graha_8(uint32_t x) { return x<9u && ((UINT32_C(495) >> x) & 1u); }
static inline unsigned reordered_graha_8(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 1u) <= 7u); }
static inline unsigned canonical_graha_9(uint32_t x) { return x<9u && ((uint32_t)(x - 7u) <= 1u); }
static inline unsigned reordered_graha_9(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((uint32_t)(y - 3u) <= 1u); }
static inline unsigned canonical_graha_10(uint32_t x) { return x<9u && ((uint32_t)(x - 0u) <= 6u); }
static inline unsigned reordered_graha_10(uint32_t x) { if(x>=9u)return 0; uint32_t y=rank_graha[x]; return ((UINT32_C(487) >> y) & 1u); }
static const uint8_t rank_house[12]={2,11,10,5,1,8,4,6,0,3,9,7};
static inline unsigned canonical_house_0(uint32_t x) { return x<12u && ((UINT32_C(585) >> x) & 1u); }
static inline unsigned reordered_house_0(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 2u) <= 3u); }
static inline unsigned canonical_house_1(uint32_t x) { return x<12u && ((UINT32_C(273) >> x) & 1u); }
static inline unsigned reordered_house_1(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 0u) <= 2u); }
static inline unsigned canonical_house_2(uint32_t x) { return x<12u && ((UINT32_C(1060) >> x) & 1u); }
static inline unsigned reordered_house_2(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 8u) <= 2u); }
static inline unsigned canonical_house_3(uint32_t x) { return x<12u && ((UINT32_C(2208) >> x) & 1u); }
static inline unsigned reordered_house_3(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 6u) <= 2u); }
static inline unsigned canonical_house_4(uint32_t x) { return x<12u && ((UINT32_C(857) >> x) & 1u); }
static inline unsigned reordered_house_4(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 0u) <= 5u); }
static inline unsigned canonical_house_5(uint32_t x) { return x<12u && ((UINT32_C(584) >> x) & 1u); }
static inline unsigned reordered_house_5(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 3u) <= 2u); }
static inline unsigned canonical_house_6(uint32_t x) { return x<12u && ((UINT32_C(272) >> x) & 1u); }
static inline unsigned reordered_house_6(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 0u) <= 1u); }
static inline unsigned canonical_house_7(uint32_t x) { return x<12u && ((UINT32_C(985) >> x) & 1u); }
static inline unsigned reordered_house_7(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 0u) <= 6u); }
static inline unsigned canonical_house_8(uint32_t x) { return x<12u && ((uint32_t)(x - 7u) <= 0u); }
static inline unsigned reordered_house_8(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_house[x]; return ((uint32_t)(y - 6u) <= 0u); }
static const uint8_t rank_sign[12]={11,5,8,2,10,4,7,1,9,3,6,0};
static inline unsigned canonical_sign_0(uint32_t x) { return x<12u && ((UINT32_C(585) >> x) & 1u); }
static inline unsigned reordered_sign_0(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(2188) >> y) & 1u); }
static inline unsigned canonical_sign_1(uint32_t x) { return x<12u && ((UINT32_C(1170) >> x) & 1u); }
static inline unsigned reordered_sign_1(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(1122) >> y) & 1u); }
static inline unsigned canonical_sign_2(uint32_t x) { return x<12u && ((UINT32_C(2340) >> x) & 1u); }
static inline unsigned reordered_sign_2(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(785) >> y) & 1u); }
static inline unsigned canonical_sign_3(uint32_t x) { return x<12u && ((UINT32_C(273) >> x) & 1u); }
static inline unsigned reordered_sign_3(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((uint32_t)(y - 9u) <= 2u); }
static inline unsigned canonical_sign_4(uint32_t x) { return x<12u && ((UINT32_C(546) >> x) & 1u); }
static inline unsigned reordered_sign_4(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((uint32_t)(y - 3u) <= 2u); }
static inline unsigned canonical_sign_5(uint32_t x) { return x<12u && ((UINT32_C(1092) >> x) & 1u); }
static inline unsigned reordered_sign_5(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((uint32_t)(y - 6u) <= 2u); }
static inline unsigned canonical_sign_6(uint32_t x) { return x<12u && ((UINT32_C(2184) >> x) & 1u); }
static inline unsigned reordered_sign_6(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((uint32_t)(y - 0u) <= 2u); }
static inline unsigned canonical_sign_7(uint32_t x) { return x<12u && ((UINT32_C(1060) >> x) & 1u); }
static inline unsigned reordered_sign_7(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(336) >> y) & 1u); }
static inline unsigned canonical_sign_8(uint32_t x) { return x<12u && ((UINT32_C(2120) >> x) & 1u); }
static inline unsigned reordered_sign_8(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(133) >> y) & 1u); }
static inline unsigned canonical_sign_9(uint32_t x) { return x<12u && ((UINT32_C(145) >> x) & 1u); }
static inline unsigned reordered_sign_9(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(3074) >> y) & 1u); }
static inline unsigned canonical_sign_10(uint32_t x) { return x<12u && ((UINT32_C(290) >> x) & 1u); }
static inline unsigned reordered_sign_10(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(560) >> y) & 1u); }
static inline unsigned canonical_sign_11(uint32_t x) { return x<12u && ((UINT32_C(580) >> x) & 1u); }
static inline unsigned reordered_sign_11(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(392) >> y) & 1u); }
static inline unsigned canonical_sign_12(uint32_t x) { return x<12u && ((UINT32_C(1160) >> x) & 1u); }
static inline unsigned reordered_sign_12(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(70) >> y) & 1u); }
static inline unsigned canonical_sign_13(uint32_t x) { return x<12u && ((UINT32_C(2320) >> x) & 1u); }
static inline unsigned reordered_sign_13(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(1537) >> y) & 1u); }
static inline unsigned canonical_sign_14(uint32_t x) { return x<12u && ((UINT32_C(545) >> x) & 1u); }
static inline unsigned reordered_sign_14(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(2072) >> y) & 1u); }
static inline unsigned canonical_sign_15(uint32_t x) { return x<12u && ((UINT32_C(1090) >> x) & 1u); }
static inline unsigned reordered_sign_15(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((uint32_t)(y - 5u) <= 2u); }
static inline unsigned canonical_sign_16(uint32_t x) { return x<12u && ((UINT32_C(2180) >> x) & 1u); }
static inline unsigned reordered_sign_16(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(259) >> y) & 1u); }
static inline unsigned canonical_sign_17(uint32_t x) { return x<12u && ((UINT32_C(265) >> x) & 1u); }
static inline unsigned reordered_sign_17(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(2564) >> y) & 1u); }
static inline unsigned canonical_sign_18(uint32_t x) { return x<12u && ((UINT32_C(530) >> x) & 1u); }
static inline unsigned reordered_sign_18(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(1064) >> y) & 1u); }
static inline unsigned canonical_sign_19(uint32_t x) { return x<12u && ((UINT32_C(2208) >> x) & 1u); }
static inline unsigned reordered_sign_19(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(19) >> y) & 1u); }
static inline unsigned canonical_sign_20(uint32_t x) { return x<12u && ((UINT32_C(321) >> x) & 1u); }
static inline unsigned reordered_sign_20(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(2688) >> y) & 1u); }
static inline unsigned canonical_sign_21(uint32_t x) { return x<12u && ((UINT32_C(642) >> x) & 1u); }
static inline unsigned reordered_sign_21(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(42) >> y) & 1u); }
static inline unsigned canonical_sign_22(uint32_t x) { return x<12u && ((UINT32_C(1284) >> x) & 1u); }
static inline unsigned reordered_sign_22(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(832) >> y) & 1u); }
static inline unsigned canonical_sign_23(uint32_t x) { return x<12u && ((UINT32_C(2568) >> x) & 1u); }
static inline unsigned reordered_sign_23(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(13) >> y) & 1u); }
static inline unsigned canonical_sign_24(uint32_t x) { return x<12u && ((UINT32_C(1041) >> x) & 1u); }
static inline unsigned reordered_sign_24(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(3136) >> y) & 1u); }
static inline unsigned canonical_sign_25(uint32_t x) { return x<12u && ((UINT32_C(2082) >> x) & 1u); }
static inline unsigned reordered_sign_25(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(49) >> y) & 1u); }
static inline unsigned canonical_sign_26(uint32_t x) { return x<12u && ((UINT32_C(69) >> x) & 1u); }
static inline unsigned reordered_sign_26(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(2432) >> y) & 1u); }
static inline unsigned canonical_sign_27(uint32_t x) { return x<12u && ((UINT32_C(138) >> x) & 1u); }
static inline unsigned reordered_sign_27(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(38) >> y) & 1u); }
static inline unsigned canonical_sign_28(uint32_t x) { return x<12u && ((UINT32_C(276) >> x) & 1u); }
static inline unsigned reordered_sign_28(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((uint32_t)(y - 8u) <= 2u); }
static inline unsigned canonical_sign_29(uint32_t x) { return x<12u && ((UINT32_C(552) >> x) & 1u); }
static inline unsigned reordered_sign_29(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((uint32_t)(y - 2u) <= 2u); }
static inline unsigned canonical_sign_30(uint32_t x) { return x<12u && ((UINT32_C(1104) >> x) & 1u); }
static inline unsigned reordered_sign_30(uint32_t x) { if(x>=12u)return 0; uint32_t y=rank_sign[x]; return ((UINT32_C(1216) >> y) & 1u); }
