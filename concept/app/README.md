# 터틀 어게인 앱 만들기

`../game.html` 을 인터넷 없이 켜지는 앱으로 싸는 폴더예요. Capacitor 9 를 써요.

## 준비물
- Node.js 24 이상
- 안드로이드: Android Studio
- 아이폰: Mac 과 Xcode

## 처음 한 번
```
cd concept/app
npm install
npm run add:android     # 안드로이드
npm run add:ios         # 아이폰 (Mac 에서)
```

## 게임을 고친 뒤마다
```
cd concept/src && python3 build.py     # game.html 새로 만들기
cd ../app && npm run android           # 또는 npm run ios
```
열린 Android Studio 나 Xcode 에서 휴대폰을 연결하고 ▶ 를 누르면 설치돼요.

## 출시 전에 꼭 할 일
- [ ] `capacitor.config.json` 의 `appId` 확인. **한 번 출시하면 바꿀 수 없어요**
- [ ] `store/privacy.html` 의 시행일과 이메일 채우고 인터넷에 올리기 (두 스토어 모두 주소를 요구해요)
- [ ] 스토어에서 "터틀 어게인", "Turtle Again" 이름이 이미 쓰이는지 검색
- [ ] 안드로이드와 아이폰 실제 기기에서 처음부터 엔딩까지 해 보기. 오래된 폰에서 버벅이지 않는지 보기
- [ ] 엔딩에 나오는 숫자를 원래 논문과 한 번 더 맞춰 보기
- [ ] 안드로이드 서명 키를 만들어 안전한 곳에 두 벌 보관
- [ ] 아이폰: Xcode 에서 `PrivacyInfo.xcprivacy` 를 넣고 UserDefaults 사용 이유로 `CA92.1` 고르기 (저장 기능 때문)
- [ ] 개발자 계정: Apple 은 해마다, Google 은 처음 한 번 비용이 들어요. 새로 만든 개인 Google 계정은 출시 전에 테스터를 모아 비공개 테스트를 해야 할 수 있어요. 금액과 조건은 가입 화면에서 확인하세요

## 폴더
| 무엇 | 어디 |
|---|---|
| 스토어 소개 글 (한/영), 설문 답 | `store/listing.md` |
| 개인정보 처리방침 | `store/privacy.html` |
| 스토어 화면 (1290×2796) | `store/screens/` |
| 앱 아이콘과 시작 화면 원본 | `assets/` |
| 저장, 진동, 공유, 뒤로 가기 연결 | `src/main.js` |
