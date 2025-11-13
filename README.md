# 빗썸 시장가 매수/매도 스크립트

빗썸 API를 사용하여 입력받은 자산을 시장가로 매수한 후 즉시 매도하는 파이썬 스크립트입니다.

## 기능

- 전체 계좌 조회 (잔액 확인)
- 시장가 매수 주문
- 시장가 매도 주문
- 주문 체결 확인
- 손익 계산

## 설치

1. 필요한 패키지 설치:
```bash
pip install -r requirements.txt
```

## 사용 방법

1. 빗썸에서 API 키 발급:
   - 빗썸 로그인 → 마이페이지 → API 관리
   - API 키와 시크릿 키를 발급받습니다

2. 환경 변수 설정:

   **방법 1: .env 파일 사용 (권장)**
   
   프로젝트 루트에 `.env` 파일을 생성하고 다음 내용을 입력하세요:
   ```
   BITHUMB_API_KEY=your_api_key_here
   BITHUMB_API_SECRET=your_api_secret_here
   ```
   
   **방법 2: 시스템 환경 변수 설정**
   
   Windows (PowerShell):
   ```powershell
   $env:BITHUMB_API_KEY="your_api_key_here"
   $env:BITHUMB_API_SECRET="your_api_secret_here"
   ```
   
   Linux/Mac:
   ```bash
   export BITHUMB_API_KEY="your_api_key_here"
   export BITHUMB_API_SECRET="your_api_secret_here"
   ```

3. 스크립트 실행:
```bash
python bithumb_buy_sell.py
```

4. 입력 정보:
   - 거래할 화폐 (예: BTC, ETH)
   - 매수할 금액 (KRW)

## 주의사항

⚠️ **실제 거래가 발생합니다!**

- 실제 자금이 사용되므로 신중하게 사용하세요
- 소액으로 먼저 테스트해보세요
- API 키와 시크릿 키는 안전하게 관리하세요
- 거래 수수료가 발생할 수 있습니다
- 시장 변동성에 따라 손실이 발생할 수 있습니다

## API 문서

- [빗썸 API 문서](https://apidocs.bithumb.com/reference/%EC%A0%84%EC%B2%B4-%EA%B3%84%EC%A2%8C-%EC%A1%B0%ED%9A%8C)
- [주문하기 API](https://apidocs.bithumb.com/reference/%EC%A3%BC%EB%AC%B8%ED%95%98%EA%B8%B0)

## 라이선스

이 스크립트는 교육 목적으로 제공됩니다. 실제 거래에 사용할 때는 충분한 테스트와 검증을 거치시기 바랍니다.

