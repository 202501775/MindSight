from datetime import date
import time

import pandas as pd
import plotly.express as px
import streamlit as st

from sample_data import KEYWORDS, PROGRESS_ROWS, REPORT_ITEMS, TIMELINE_ROWS


st.set_page_config(
    page_title="Mindsight",
    page_icon="MS",
    layout="wide",
)


def render_header():
    st.title("Mindsight")
    st.caption(
        "상담사가 놓칠 수 있는 정서 변화 신호를 정리해주는 "
        "멀티모달 AI 상담 보조 시스템"
    )


def render_notice():
    st.info(
        "Mindsight는 진단 도구가 아니라 상담 보조 도구입니다. "
        "AI는 학생의 상태를 단정하지 않고, 상담사가 다시 확인하면 좋은 관찰 구간을 제안합니다."
    )


def render_upload_tab():
    st.header("상담 영상 업로드")
    st.write("학생 실명 대신 학생 코드를 사용해 상담 데이터를 관리합니다.")

    col_left, col_right = st.columns([1, 1.2])

    with col_left:
        student_code = st.text_input("학생 코드", value="S-2026-001")
        counsel_date = st.date_input("상담 날짜", value=date.today())
        counsel_type = st.selectbox(
            "상담 유형",
            ["정기 상담", "위기 상담", "또래 관계", "학업 스트레스", "가정 문제"],
        )
        consent = st.checkbox("학생 및 보호자 동의가 확인되었습니다.", value=True)

    with col_right:
        uploaded_file = st.file_uploader(
            "상담 영상 파일 업로드",
            type=["mp4", "mov", "avi", "m4v"],
        )
        if uploaded_file:
            st.video(uploaded_file)
        else:
            st.empty().container().write("발표 시에는 팀원이 연기한 샘플 상담 영상을 업로드하면 됩니다.")

    if st.button("분석 시작", type="primary", disabled=not consent):
        st.session_state["analysis_started"] = True
        st.session_state["student_code"] = student_code
        st.session_state["counsel_date"] = counsel_date
        st.session_state["counsel_type"] = counsel_type
        st.success("분석이 시작되었습니다. 상단의 '분석 진행' 탭에서 진행 상태를 확인하세요.")


def render_analysis_tab():
    st.header("AI 분석 진행 상태")

    if not st.session_state.get("analysis_started"):
        st.warning("먼저 '상담 업로드' 탭에서 분석 시작 버튼을 눌러주세요.")
        return

    progress_df = pd.DataFrame(PROGRESS_ROWS)
    st.dataframe(progress_df, use_container_width=True, hide_index=True)

    progress = st.progress(0)
    status = st.empty()
    steps = [
        "영상 분석: 표정, 시선, 자세 변화 추출",
        "음성 분석: 음량, 침묵, 말 속도 추출",
        "텍스트 분석: 주요 키워드와 부정 표현 추출",
        "멀티모달 통합 분석: 언어-비언어 신호 불일치 탐지",
        "상담 리포트 생성",
    ]

    for idx, step in enumerate(steps, start=1):
        status.write(step)
        progress.progress(idx / len(steps))
        time.sleep(0.15)

    st.success("분석이 완료되었습니다. '상담 대시보드' 탭에서 결과를 확인하세요.")


def render_dashboard_tab():
    st.header("상담 분석 대시보드")

    if not st.session_state.get("analysis_started"):
        st.warning("먼저 '상담 업로드' 탭에서 분석 시작 버튼을 눌러주세요.")
        return

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("주요 키워드", f"{len(KEYWORDS)}개")
    col2.metric("주의 깊게 볼 구간", f"{len(TIMELINE_ROWS)}개")
    col3.metric("언어-비언어 불일치", "2회")
    col4.metric("추천 후속 질문", f"{len(REPORT_ITEMS)}개")

    st.subheader("주요 상담 키워드")
    st.write(" ".join(f"`{keyword}`" for keyword in KEYWORDS))

    st.subheader("주의 깊게 볼 구간")
    timeline_df = pd.DataFrame(TIMELINE_ROWS)
    st.dataframe(timeline_df, use_container_width=True, hide_index=True)

    st.subheader("정서 변화 타임라인")
    chart_data = pd.DataFrame(
        {
            "시간": ["00:00", "03:12", "07:45", "12:20", "15:00"],
            "주의 신호 강도": [1, 4, 5, 4, 2],
        }
    )
    fig = px.line(
        chart_data,
        x="시간",
        y="주의 신호 강도",
        markers=True,
        title="상담 중 주의 신호 변화",
    )
    fig.update_layout(yaxis_range=[0, 5])
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("상담 요약")
    st.write(
        "이번 상담에서는 친구 관계와 학업 부담이 반복적으로 언급되었습니다. "
        "특히 일부 구간에서 학생의 언어적 표현과 표정, 시선, 음성 신호가 어긋나는 모습이 관찰되어 "
        "상담사의 추가 확인이 필요합니다."
    )


def render_report_tab():
    st.header("상세 상담 리포트")

    if not st.session_state.get("analysis_started"):
        st.warning("먼저 '상담 업로드' 탭에서 분석 시작 버튼을 눌러주세요.")
        return

    for item in REPORT_ITEMS:
        with st.expander(f"{item['time']} 상담사 검토 구간", expanded=True):
            col_left, col_right = st.columns([1.2, 1])
            with col_left:
                st.write(f"**학생 발화:** {item['speech']}")
                st.write(f"**관찰 신호:** {item['signals']}")
                st.write(f"**상담사 참고:** {item['meaning']}")
                st.write(f"**추천 질문:** {item['question']}")
            with col_right:
                st.text_area("상담사 메모", key=f"memo_{item['time']}")

    report_text = build_report_text()
    st.download_button(
        label="리포트 다운로드",
        data=report_text,
        file_name="mindsight_report.txt",
        mime="text/plain",
    )


def build_report_text():
    lines = [
        "Mindsight 상담 리포트",
        "",
        "주의: 본 리포트는 진단 결과가 아니라 상담사의 판단을 보조하기 위한 관찰 자료입니다.",
        "",
        "주요 키워드: " + ", ".join(KEYWORDS),
        "",
        "상담사 검토 구간",
    ]
    for item in REPORT_ITEMS:
        lines.extend(
            [
                f"- {item['time']}",
                f"  학생 발화: {item['speech']}",
                f"  관찰 신호: {item['signals']}",
                f"  상담사 참고: {item['meaning']}",
                f"  추천 질문: {item['question']}",
            ]
        )
    return "\n".join(lines)


def main():
    render_header()
    render_notice()

    tabs = st.tabs(
        [
            "1. 상담 업로드",
            "2. 분석 진행",
            "3. 상담 대시보드",
            "4. 상세 리포트",
        ]
    )

    with tabs[0]:
        render_upload_tab()
    with tabs[1]:
        render_analysis_tab()
    with tabs[2]:
        render_dashboard_tab()
    with tabs[3]:
        render_report_tab()


if __name__ == "__main__":
    main()
