import sys
import os
import requests
import random
import psutil       # CPU & 배터리 감시용
import webbrowser   # 유튜브 검색용
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QMenu, QAction
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap

# ==========================================
# 🔧 설정 구간
# ==========================================
CITY_NAME = "Seoul"
API_KEY = "c1889d1b7422033922448e46d5e2df55"
TEST_MODE = False           # 시연할 땐 True로 바꾸면 랜덤으로 변신함!

# 🎵 짱구의 추천 노래 리스트
MUSIC_DB = {
    "Clear": [
        "NewJeans - Hype Boy", "NewJeans - ETA", "Red Velvet - 빨간 맛",
        "아이유 - Blueming", "오마이걸 - Dolphin", "세븐틴 - 아주 NICE",
        "Bruno Mars - Treasure", "Taylor Swift - Shake It Off",
        "방탄소년단(BTS) - Dynamite", "박재범 - 좋아 (Joah)", 
        "볼빨간사춘기 - 여행", "ZICO - Artist", "Justin Bieber - Peaches", 
    ],
    "Rain": [
        "폴킴 - 비", "헤이즈 - 비도 오고 그래서", "에픽하이 - 우산 (Feat. 윤하)",
        "윤하 - 우산", "아이유 - 레인 드롭", "태연 - Rain",
        "비스트 - 비가 오는 날엔", "럼블피쉬 - 비와 당신",
        "Adele - Someone Like You", "Lauv - I Like Me Better",
        "Crush - 잊어버리지마", "폴킴 - 모든 날, 모든 순간",
        "이무진 - 비와 당신", "잔나비 - 주저하는 연인들을 위해",
        "Maroon 5 - Sunday Morning"
    ],
    "Snow": [
        "박효신 - 눈의 꽃", "EXO - 첫 눈", "아이유 - 미리 메리 크리스마스",
        "성시경 - 거리에서", "미스터투 - 하얀 겨울", "터보 - White Love",
         "Ariana Grande - Santa Tell Me", "Wham! - Last Christmas", "Sia - Snowman",
        "정승환 - 눈사람", "에일리 - 첫눈처럼 너에게 가겠다",
        "이석훈 - 10가지 이유", "조정석 - 아로하"
    ],
    "Clouds": [
        "10cm - 스토커", "아이유 - 밤편지", "혁오 - Wi Ing Wi Ing",
        "DEAN - instagram", "백예린 - Square (2017)",
        "검정치마 - 모든 언어", "Zion.T - 꺼내 먹어요",
        "AKMU - 오랜 날 오랜 밤", "Crush - Sofa",
        "Charlie Puth - Attention", "Sam Smith - Stay With Me",
        "Ed Sheeran - Photograph", "Offonoff - 춤",
        "로꼬, 화사 - 주지마", "헤이즈 - 돌아오지마"
    ],
    "CPU_HOT": [
        "방탄소년단(BTS) - 불타오르네 (FIRE)", "포미닛 - Hot Issue",
        "소방차 - 어젯밤 이야기", "빅뱅 - 뱅뱅뱅",
        "싸이 - 챔피언", "Stray Kids - 神메뉴 (God's Menu)",
        "NCT 127 - 영웅 (Kick It)", "2PM - 우리집",
        "블랙핑크 - 뚜두뚜두", "Imagine Dragons - Believer",
        "Bon Jovi - It's My Life", "Norazo - 슈퍼맨",
        "무한궤도 - 그대에게", "에스파 - Next Level",
        "부석순 - 파이팅 해야지"
    ],
    "HUNGRY": [
        "윤종신 - 팥빙수", "자이언티 - 꺼내 먹어요",
        "NewJeans - Cookie", "악뮤 - 라면인건가",
        "레드벨벳 - Ice Cream Cake", "방탄소년단 - Butter",
        "10cm - 아메리카노", "아이유 - 마쉬멜로우",
        "God - 어머님께 (짜장면)", "제시 - 눈누난나",
        "동방신기 - 주문 (Mirotic)", "마마무 - 넌 is 뭔들"
    ]
}
# ==========================================

class WeatherJjanggu(QWidget):
    def __init__(self):
        super().__init__()
        self.current_state = "Clear" # 현재 상태 저장용
        self.initUI()
        self.update_status() 

        # 3초마다 상태 업데이트
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_status)
        self.timer.start(3000)

    def initUI(self):
        # 1. 윈도우 설정 (투명, 테두리 없음, 항상 맨 아래)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnBottomHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # 2. 짱구 크기 설정 (400x400)
        self.resize(400, 400) 
        
        # 3. 이미지 라벨(액자) 만들기
        self.lbl_img = QLabel(self)
        self.lbl_img.resize(300, 300)
        self.lbl_img.setScaledContents(True) 

        # 4. 말풍선 설정
        self.lbl_text = QLabel(self)
        self.lbl_text.setStyleSheet(
            "background-color: white; border: 2px solid black; border-radius: 10px; padding: 8px; font-weight: bold;"
        )
        self.lbl_text.hide()

        # ==========================================
        # 📌 화면 오른쪽 위로 위치 고정
        # ==========================================
        screen = QApplication.primaryScreen().availableGeometry()
        new_x = screen.width() - self.width() - 20
        new_y = 20 
        self.move(new_x, new_y)
        
        self.show()

    def set_image(self, file_name):
        """이미지를 교체하는 함수"""
        if os.path.exists(file_name):
            pixmap = QPixmap(file_name)
            self.lbl_img.setPixmap(pixmap)
        else:
            self.lbl_img.setText(file_name) # 이미지 없으면 글자로 표시

    def update_status(self):
        """테스트 모드면 모든 상태 랜덤, 아니면 실제 센서/날씨 확인"""
        
        # 1. 테스트 모드인지 확인
        if TEST_MODE:
            state_list = ["Clear", "Rain", "Snow", "Clouds", "CPU_HOT", "HUNGRY"]
            self.current_state = random.choice(state_list)
            # print(f"🎲 테스트 랜덤 상태: {self.current_state}") # 시연 때는 주석 처리해도 됨

        # 2. 실전 모드 (진짜 센서값 확인)
        else:
            # (1) CPU 확인
            cpu_usage = psutil.cpu_percent()
            if cpu_usage > 30: # 30%만 넘어도 뜨겁다고 판단 (시연용, 원래는 80 권장)
                self.current_state = "CPU_HOT"
            
            # (2) 배터리 확인
            elif (psutil.sensors_battery() and 
                  psutil.sensors_battery().percent < 20 and 
                  not psutil.sensors_battery().power_plugged):
                self.current_state = "HUNGRY"
            
            # (3) 날씨 확인 (API)
            else:
                try:
                    url = f"http://api.openweathermap.org/data/2.5/weather?q={CITY_NAME}&appid={API_KEY}"
                    res = requests.get(url)
                    data = res.json()
                    self.current_state = data['weather'][0]['main']
                except:
                    self.current_state = "Clear"

        # ==========================================
        # 3. 결정된 상태에 따라 이미지 교체
        # ==========================================
        if self.current_state == "CPU_HOT":
            self.set_image("sweat.png")
            
        elif self.current_state == "HUNGRY":
            self.set_image("hungry.png")

        elif "Rain" in self.current_state:
            self.set_image("rain.png")
        elif "Snow" in self.current_state:
            self.set_image("snow.png")
        elif "Clear" in self.current_state:
            self.set_image("sunny.png")
        else:
            self.set_image("cloud.png")

    # --- [좌클릭] 노래 추천 + 유튜브 열기 ---
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.old_pos = event.globalPos()
            
            # 노래 추천 로직
            song_list = MUSIC_DB.get(self.current_state, MUSIC_DB["Clouds"])
            recommend_song = random.choice(song_list)
            
            # 상태별 멘트
            if self.current_state == "CPU_HOT":
                ment = f"🔥 으악 뜨거워!\n추천: {recommend_song}"
            elif self.current_state == "HUNGRY":
                ment = f"🔋 밥 좀 주세요..\n추천: {recommend_song}"
            else:
                ment = f"🎵 짱구의 추천곡:\n{recommend_song}"
            
            # 📌 유튜브 열기 (이게 빠져있어서 추가했습니다!)
            webbrowser.open(f"https://www.youtube.com/results?search_query={recommend_song}")

            # 말풍선 띄우기
            self.lbl_text.setText(ment)
            self.lbl_text.adjustSize()
            self.lbl_text.move(60, 190) # 위치 조정
            self.lbl_text.raise_()      # 맨 앞으로 가져오기
            self.lbl_text.show()
            
            # 3초 뒤에 사라짐
            QTimer.singleShot(3000, self.lbl_text.hide)

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            delta = event.globalPos() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPos()
            
    # --- [우클릭] 메뉴 (종료 & 새로고침) ---
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet(
            "background-color: white; border: 1px solid gray; padding: 5px; font-weight: bold;"
        )

        # 1. 새로고침
        refresh_action = QAction("🔄 상태 새로고침", self)
        refresh_action.triggered.connect(self.update_status)
        menu.addAction(refresh_action)
        
        # 2. 종료
        quit_action = QAction("❌ 짱구 보내주기 (종료)", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        menu.exec_(event.globalPos())

if __name__ == '__main__':
    app = QApplication(sys.argv)
    pet = WeatherJjanggu()
    sys.exit(app.exec_())