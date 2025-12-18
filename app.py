import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- 설정: 저장할 폴더 및 파일 세팅 ---
UPLOAD_FOLDER = "evidence_photos"
LOG_FILE = "quality_log.csv"

# 폴더가 없으면 새로 만듭니다
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 엑셀 파일이 없으면 새로 만듭니다
if not os.path.exists(LOG_FILE):
    df = pd.DataFrame(columns=["날짜", "시간", "협력사명", "공정명", "보고유형", "특이사항", "파일명"])
    df.to_csv(LOG_FILE, index=False)

# --- 앱 화면 디자인 시작 ---
st.title("🛡️ 2/3차 협력사 품질 관리")
st.markdown("---")

# 사이드바 메뉴 (왼쪽)
mode = st.sidebar.radio("메뉴 선택", ["협력사 보고용 (현장)", "관리자 확인용 (본사)"])

# === [1] 협력사 보고 화면 ===
if mode == "협력사 보고용 (현장)":
    st.header("📸 현장 사진 전송")
    st.info("작업 시작 전/후 사진을 반드시 촬영해주세요.")
    
    # 1. 정보 입력
    col1, col2 = st.columns(2)
    with col1:
        # 여기에 협력사 이름을 수정해서 넣으세요
        company_name = st.selectbox("협력사 선택", ["A정밀(2차)", "B도금(2차)", "C주물(3차)", "기타"])
    with col2:
        process_name = st.text_input("공정명 입력", placeholder="예: 1라인 용접")
        
    report_type = st.radio("언제 찍은 사진인가요?", ["✅ 작업 시작 전", "🔍 중간 점검", "🏁 작업 종료 후"], horizontal=True)
    
    # 2. 사진 촬영 (카메라가 켜집니다)
    img_file = st.camera_input("여기를 눌러 사진을 찍으세요")
    
    memo = st.text_area("특이사항 (선택)", placeholder="이상 없으면 비워두세요.")

    # 3. 전송 버튼
    if st.button("보고서 제출하기", use_container_width=True):
        if img_file is None:
            st.error("사진을 찍어야 제출됩니다!")
        elif not process_name:
            st.warning("공정 이름을 입력해주세요!")
        else:
            # 현재 시간 구하기
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            
            # 파일 이름 자동으로 짓기 (날짜_시간_업체명.jpg)
            file_name = f"{company_name}_{report_type}_{now.strftime('%Y%m%d_%H%M%S')}.jpg"
            save_path = os.path.join(UPLOAD_FOLDER, file_name)
            
            # 사진 저장
            with open(save_path, "wb") as f:
                f.write(img_file.getbuffer())
            
            # 엑셀(CSV)에 기록 한 줄 추가
            new_data = pd.DataFrame({
                "날짜": [date_str],
                "시간": [time_str],
                "협력사명": [company_name],
                "공정명": [process_name],
                "보고유형": [report_type],
                "특이사항": [memo],
                "파일명": [file_name]
            })
            
            # 기존 파일에 이어쓰기
            new_data.to_csv(LOG_FILE, mode='a', header=False, index=False)
            
            st.success(f"전송 완료! ({time_str})")
            st.balloons() # 풍선 효과

# === [2] 관리자 확인 화면 ===
elif mode == "관리자 확인용 (본사)":
    st.header("📊 협력사 현장 현황판")
    
    # 간단한 비밀번호 (원하면 바꾸세요)
    password = st.text_input("관리자 암호", type="password")
    
    if password == "1234":
        # 파일이 있으면 불러오기
        if os.path.exists(LOG_FILE):
            try:
                df_log = pd.read_csv(LOG_FILE)
            except:
                df_log = pd.read_csv(LOG_FILE, names=["날짜", "시간", "협력사명", "공정명", "보고유형", "특이사항", "파일명"])

            # 데이터 정리
            df_log = df_log[df_log["날짜"] != "날짜"]
            
            st.write(f"총 **{len(df_log)}**건의 보고가 있습니다.")
            
            # 표 보여주기
            st.dataframe(df_log[["날짜", "시간", "협력사명", "보고유형", "공정명", "특이사항"]], use_container_width=True)
            
            # 사진 갤러리처럼 보여주기
            st.subheader("📸 사진 검증")
            if not df_log.empty:
                for idx, row in df_log.iterrows():
                    file_path = os.path.join(UPLOAD_FOLDER, str(row["파일명"]))
                    if os.path.exists(file_path):
                        st.image(file_path, caption=f"[{row['날짜']} {row['시간']}] {row['협력사명']} - {row['공정명']}")
                        st.markdown("---")
            else:
                st.info("아직 보고된 내용이 없습니다.")
                
    elif password:
        st.error("암호가 틀렸습니다.")