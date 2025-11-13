"""
빗썸 API를 사용한 시장가 매수/매도 스크립트
입력받은 자산을 시장가로 매수한 후 즉시 매도합니다.
"""

import os
import time
import uuid
import hashlib
import requests
from urllib.parse import urlencode
from dotenv import load_dotenv
import jwt

# .env 파일에서 환경 변수 로드
load_dotenv()


class BithumbTrader:
    """빗썸 자동매매 클라이언트"""
    
    def __init__(self, access_key: str, secret_key: str):
        self.access_key = access_key
        self.secret_key = secret_key
        self.api_url = 'https://api.bithumb.com'
    
    def _get_token(self, query_params=None):
        """
        JWT 토큰 생성 (빗썸 API 문서 예제 기반)
        https://apidocs.bithumb.com/docs/인증-헤더-만들기
        """
        payload = {
            'access_key': self.access_key,
            'nonce': str(uuid.uuid4()),
            'timestamp': round(time.time() * 1000)
        }
        
        # POST 요청 시 query_hash 추가
        if query_params:
            # urlencode를 사용하여 쿼리 스트링 생성 (문서 예제와 동일)
            query = urlencode(query_params).encode()
            
            # 디버깅: 쿼리 바이트 출력
            print(f"🔍 쿼리 바이트: {query}")
            
            # SHA512 해시 생성 (문서 예제와 동일)
            hash_obj = hashlib.sha512()
            hash_obj.update(query)
            query_hash = hash_obj.hexdigest()
            
            # 디버깅: 해시 출력
            print(f"🔍 쿼리 해시: {query_hash[:50]}...")
            
            payload['query_hash'] = query_hash
            payload['query_hash_alg'] = 'SHA512'
        
        jwt_token = jwt.encode(payload, self.secret_key, algorithm='HS256')
        return f'Bearer {jwt_token}'
    
    def get_accounts(self):
        """전체 계좌 조회"""
        headers = {'Authorization': self._get_token()}
        response = requests.get(f"{self.api_url}/v1/accounts", headers=headers)
        return response.json()
    
    def get_order_chance(self, market):
        """주문 가능 정보 조회"""
        params = {'market': market}
        headers = {'Authorization': self._get_token(params)}
        response = requests.get(
            f"{self.api_url}/v1/orders/chance",
            headers=headers,
            params=params
        )
        return response.json()
    
    def place_order(self, market, side, ord_type, volume=None, price=None):
        """
        주문하기
        
        Args:
            market: 마켓 ID (예: 'KRW-BTC')
            side: 'bid'(매수) 또는 'ask'(매도)
            ord_type: 'price'(시장가 매수), 'market'(시장가 매도), 'limit'(지정가)
            volume: 주문 수량 (시장가 매도/지정가 시 필수)
            price: 주문 가격 (시장가 매수/지정가 시 필수)
        """
        params = {
            'market': market,
            'side': side,
            'ord_type': ord_type
        }
        
        if volume:
            params['volume'] = str(volume)
        if price:
            params['price'] = str(price)
        
        print(f"🔍 주문 파라미터: {params}")
        
        # JWT 토큰 생성 (쿼리 해시 포함)
        headers = {
            'Authorization': self._get_token(params),
            'Content-Type': 'application/json; charset=utf-8'
        }
        
        # JSON 형식으로 전송 (API 문서 권장)
        response = requests.post(
            f"{self.api_url}/v1/orders",
            headers=headers,
            json=params
        )
        
        result = response.json()
        
        if response.status_code != 200:
            print(f"⚠️ 상태 코드: {response.status_code}")
            print(f"⚠️ 응답: {result}")
        
        return result
    
    def get_order(self, order_uuid):
        """개별 주문 조회"""
        params = {'uuid': order_uuid}
        headers = {'Authorization': self._get_token(params)}
        response = requests.get(
            f"{self.api_url}/v1/order",
            headers=headers,
            params=params
        )
        return response.json()


def buy_and_sell(trader, currency, amount):
    """시장가 매수 후 즉시 매도"""
    market = f'KRW-{currency}'
    
    print(f"\n{'='*50}")
    print(f"시장가 매수/매도: {currency}")
    print(f"마켓: {market}, 금액: {amount:,} KRW")
    print(f"{'='*50}\n")
    
    # 1. 주문 가능 정보 조회
    print("[1] 주문 가능 정보 조회...")
    chance = trader.get_order_chance(market)
    
    if 'error' in chance:
        print(f"❌ 실패: {chance['error']}")
        return
    
    krw_balance = float(chance['bid_account']['balance'])
    print(f"✅ KRW 잔액: {krw_balance:,.0f} KRW\n")
    
    if krw_balance < amount:
        print(f"❌ 잔액 부족")
        return
    
    # 2. 시장가 매수
    print(f"[2] {currency} 시장가 매수...")
    buy_order = trader.place_order(
        market=market,
        side='bid',
        ord_type='price',  # 시장가 매수
        price=amount
    )
    
    if 'error' in buy_order:
        print(f"❌ 매수 실패: {buy_order['error']}")
        return
    
    buy_uuid = buy_order['uuid']
    print(f"✅ 매수 주문 접수 (UUID: {buy_uuid})\n")
    
    # 3. 매수 체결 확인
    print("[3] 매수 체결 확인 중...")
    time.sleep(3)
    
    buy_result = trader.get_order(buy_uuid)
    
    if 'error' in buy_result:
        print(f"❌ 조회 실패: {buy_result['error']}")
        return
    
    executed_volume = buy_result['executed_volume']
    state = buy_result['state']
    
    print(f"✅ 체결 수량: {executed_volume} {currency}")
    print(f"   상태: {state}\n")
    
    if float(executed_volume) == 0:
        print("❌ 체결 수량이 0입니다")
        return
    
    # 4. 시장가 매도
    print(f"[4] {currency} 시장가 매도...")
    sell_order = trader.place_order(
        market=market,
        side='ask',
        ord_type='market',  # 시장가 매도
        volume=executed_volume
    )
    
    if 'error' in sell_order:
        print(f"❌ 매도 실패: {sell_order['error']}")
        return
    
    sell_uuid = sell_order['uuid']
    print(f"✅ 매도 주문 접수 (UUID: {sell_uuid})\n")
    
    # 5. 매도 체결 확인
    print("[5] 매도 체결 확인 중...")
    time.sleep(3)
    
    sell_result = trader.get_order(sell_uuid)
    
    if 'error' in sell_result:
        print(f"❌ 조회 실패: {sell_result['error']}")
        return
    
    sell_volume = sell_result['executed_volume']
    sell_state = sell_result['state']
    
    # 체결 금액 계산
    trades = sell_result.get('trades', [])
    sell_total = sum(float(t['funds']) for t in trades)
    
    print(f"✅ 체결 수량: {sell_volume} {currency}")
    print(f"   상태: {sell_state}")
    
    # 손익 계산
    print(f"\n{'='*50}")
    print(f"거래 완료")
    print(f"{'='*50}")
    print(f"매수 금액: {amount:,.0f} KRW")
    print(f"매도 금액: {sell_total:,.0f} KRW")
    if sell_total > 0:
        profit = sell_total - amount
        print(f"손익: {profit:+,.0f} KRW ({profit/amount*100:+.2f}%)")
    print(f"{'='*50}\n")


def main():
    print("\n" + "="*50)
    print("빗썸 시장가 매수/매도 스크립트")
    print("="*50 + "\n")
    
    # API 키 로드
    access_key = os.getenv('BITHUMB_API_KEY', '').strip()
    secret_key = os.getenv('BITHUMB_API_SECRET', '').strip()
    
    if not access_key or not secret_key:
        print("❌ 환경 변수를 설정해주세요:")
        print("   BITHUMB_API_KEY")
        print("   BITHUMB_API_SECRET")
        print("\n.env 파일 예시:")
        print("   BITHUMB_API_KEY=your_key")
        print("   BITHUMB_API_SECRET=your_secret")
        return
    
    # 트레이더 생성
    trader = BithumbTrader(access_key, secret_key)
    
    # 거래 정보 입력
    currency = input("거래할 화폐 (예: BTC, ETH): ").strip().upper()
    amount_str = input("매수 금액 (KRW): ").strip()
    
    try:
        amount = float(amount_str)
        if amount <= 0:
            print("❌ 금액은 0보다 커야 합니다")
            return
    except ValueError:
        print("❌ 올바른 금액을 입력해주세요")
        return
    
    # 확인
    confirm = input(f"\n{currency}를 {amount:,.0f} KRW로 매수 후 즉시 매도하시겠습니까? (y/n): ")
    if confirm.lower() != 'y':
        print("취소되었습니다")
        return
    
    # 실행
    try:
        buy_and_sell(trader, currency, amount)
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
