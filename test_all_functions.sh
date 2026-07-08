#!/bin/bash

API_URL="https://204s9nimz0.execute-api.us-east-1.amazonaws.com/prod/chat"

echo "=========================================="
echo "부품 재고 발주 Agent 전체 기능 테스트"
echo "=========================================="

# 1. 초기 인사
echo -e "\n[1] 초기 인사 테스트"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"안녕","sessionId":"test-1"}' | python -c "import sys,json; print(json.load(sys.stdin)['reply'][:100])"

# 2. 재고 조회 - ECAP-2516
echo -e "\n[2] 재고 조회: ECAP-2516"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"ECAP-2516 재고 확인","sessionId":"test-2"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if 'ECAP-2516' in r or '세라믹' in r else '✗ 실패'); print(r[:150])"

# 3. 재고 조회 - RES-0805-10K
echo -e "\n[3] 재고 조회: RES-0805-10K"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"RES-0805-10K","sessionId":"test-3"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if 'RES-0805-10K' in r or '저항' in r else '✗ 실패'); print(r[:150])"

# 4. 재고 조회 - IC-ATmega328P
echo -e "\n[4] 재고 조회: IC-ATmega328P"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"IC-ATmega328P","sessionId":"test-4"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if 'ATmega' in r or '마이크로' in r else '✗ 실패'); print(r[:150])"

# 5. 재고 조회 - LED-5MM-RED
echo -e "\n[5] 재고 조회: LED-5MM-RED"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"LED-5MM-RED 재고","sessionId":"test-5"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if 'LED' in r else '✗ 실패'); print(r[:150])"

# 6. 재고 조회 - CONN-USB-C
echo -e "\n[6] 재고 조회: CONN-USB-C"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"CONN-USB-C","sessionId":"test-6"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if 'USB' in r or 'CONN' in r else '✗ 실패'); print(r[:150])"

# 7. 견적 비교 - ECAP-2516
echo -e "\n[7] 견적 비교: ECAP-2516"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"ECAP-2516 견적 비교","sessionId":"test-7"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if '견적' in r and '추천' in r else '✗ 실패'); print(r[:150])"

# 8. 견적 비교 - IC-ATmega328P
echo -e "\n[8] 견적 비교: IC-ATmega328P"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"IC-ATmega328P 견적","sessionId":"test-8"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if '견적' in r and '추천' in r else '✗ 실패'); print(r[:150])"

# 9. 발주 신청
echo -e "\n[9] 발주 신청 테스트"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"대구전자로 2000개 발주해줘","sessionId":"test-9"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if '발주' in r else '✗ 실패'); print(r[:150])"

# 10. 부품 ID 없이 재고 요청
echo -e "\n[10] 부품 ID 없이 재고 요청"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"재고 확인해줘","sessionId":"test-10"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if '부품 ID' in r else '✗ 실패'); print(r[:100])"

# 11. 부품 ID 없이 견적 요청
echo -e "\n[11] 부품 ID 없이 견적 요청"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"견적 비교해줘","sessionId":"test-11"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if '어떤 부품' in r else '✗ 실패'); print(r[:100])"

# 12. 대소문자 혼합 테스트
echo -e "\n[12] 대소문자 혼합: ic-atmega328p"
curl -s -X POST "$API_URL" -H "Content-Type: application/json" \
  -d '{"message":"ic-atmega328p","sessionId":"test-12"}' | python -c "import sys,json; r=json.load(sys.stdin)['reply']; print('✓ 성공' if '마이크로' in r or 'AVR' in r else '✗ 실패'); print(r[:100])"

echo -e "\n=========================================="
echo "테스트 완료!"
echo "=========================================="
