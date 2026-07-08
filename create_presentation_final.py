"""
PowerPoint 발표 자료 최종 버전 (문제 상황 슬라이드 추가)
- 16:9 와이드스크린
- Slide 0: 문제 상황 (신규 추가)
- Slide 1: 아이디어 선정 과정
- Slide 2: 시스템 구조 & 개발 계획
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# 색상 정의
AWS_DARK_BLUE = RGBColor(35, 47, 62)
AWS_LIGHT_BLUE = RGBColor(31, 115, 183)
AWS_ORANGE = RGBColor(255, 153, 0)
WHITE = RGBColor(255, 255, 255)
LIGHT_GRAY = RGBColor(245, 246, 247)
MEDIUM_GRAY = RGBColor(200, 200, 200)
DARK_GRAY = RGBColor(100, 100, 100)
BLACK = RGBColor(0, 0, 0)
RED = RGBColor(220, 53, 69)
YELLOW = RGBColor(255, 242, 204)

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 0: 문제 상황 (신규)
    create_slide0_problem(prs)

    # Slide 1: 아이디어 선정
    create_slide1_ideas(prs)

    # Slide 2: 시스템 구조
    create_slide2_system(prs)

    filename = '팀별_개발_준비_발표_최종.pptx'
    prs.save(filename)
    print(f"PowerPoint 파일이 생성되었습니다: {filename}")
    print("- 3장 구성 (문제 상황 + 아이디어 + 시스템)")
    print("- 16:9 와이드스크린")

def add_rounded_rect(slide, left, top, width, height, fill_color, line_color=None, line_width=1):
    """둥근 사각형 추가"""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    return shape

def create_slide0_problem(prs):
    """Slide 0: 문제 상황"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # 헤더
    header = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(1), AWS_DARK_BLUE)

    title = slide.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(12.333), Inches(0.5))
    tf = title.text_frame
    tf.text = "경북 제조업 조달의 현실 - 왜 지능형 Agent가 필요한가?"
    tf.paragraphs[0].font.size = Pt(42)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # 왼쪽: 3대 병목
    left_bg = add_rounded_rect(slide, Inches(0.4), Inches(1.3), Inches(6.3), Inches(5.9), LIGHT_GRAY, RED, 3)

    problem_title = slide.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(5.9), Inches(0.4))
    ptf = problem_title.text_frame
    ptf.text = "🔴 현재 워크플로의 3대 병목"
    ptf.paragraphs[0].font.size = Pt(26)
    ptf.paragraphs[0].font.bold = True
    ptf.paragraphs[0].font.color.rgb = RED

    problems = [
        {"num": "1️⃣", "title": "수작업 입력 (1시간/일)",
         "desc": ["• 수기 생산일지 → 엑셀 재입력", "• 3교대 인수인계 누락·오기", "→ 데이터 신뢰성 붕괴"]},
        {"num": "2️⃣", "title": "경험 의존 판단",
         "desc": ["• 안전재고 기준 부재", "• 담당자 머릿속 지식", "→ 속인화, 퇴사 시 마비"]},
        {"num": "3️⃣", "title": "채널 분산 발주",
         "desc": ["• 카톡/전화/이메일/엑셀", "• 동일 데이터 중복 입력", "→ 오류 발생"]}
    ]

    y_pos = 2.2
    for prob in problems:
        # 문제 번호 + 제목
        p_title = slide.shapes.add_textbox(Inches(0.8), Inches(y_pos), Inches(5.5), Inches(0.3))
        ptf = p_title.text_frame
        ptf.text = f"{prob['num']} {prob['title']}"
        ptf.paragraphs[0].font.size = Pt(18)
        ptf.paragraphs[0].font.bold = True
        ptf.paragraphs[0].font.color.rgb = AWS_DARK_BLUE

        # 설명
        y_pos += 0.35
        for desc in prob['desc']:
            d_box = slide.shapes.add_textbox(Inches(1), Inches(y_pos), Inches(5.3), Inches(0.25))
            dtf = d_box.text_frame
            dtf.text = desc
            dtf.paragraphs[0].font.size = Pt(14)
            dtf.paragraphs[0].font.color.rgb = DARK_GRAY
            y_pos += 0.25

        y_pos += 0.3

    # 오른쪽 상단: 비즈니스 영향
    impact_bg = add_rounded_rect(slide, Inches(7), Inches(1.3), Inches(5.9), Inches(2.8), WHITE, AWS_ORANGE, 2)

    impact_title = slide.shapes.add_textbox(Inches(7.2), Inches(1.5), Inches(5.5), Inches(0.4))
    itf = impact_title.text_frame
    itf.text = "📊 비즈니스 영향"
    itf.paragraphs[0].font.size = Pt(24)
    itf.paragraphs[0].font.bold = True
    itf.paragraphs[0].font.color.rgb = AWS_ORANGE

    impacts = [
        "• 생산 능력 15~20% 감소 (2023-2024 부품 부족)",
        "• 긴급 발주 비용 증가",
        "• 과잉 재고 → 운전자금 악화",
        "• 결품 → 생산 라인 중단 → 납기 지연"
    ]

    y_pos = 2.1
    for impact in impacts:
        i_box = slide.shapes.add_textbox(Inches(7.4), Inches(y_pos), Inches(5.3), Inches(0.4))
        itf = i_box.text_frame
        itf.text = impact
        itf.paragraphs[0].font.size = Pt(15)
        itf.paragraphs[0].font.color.rgb = DARK_GRAY
        y_pos += 0.45

    # 오른쪽 하단: 해결 방향
    solution_bg = add_rounded_rect(slide, Inches(7), Inches(4.3), Inches(5.9), Inches(2.9), AWS_ORANGE)

    sol_title = slide.shapes.add_textbox(Inches(7.2), Inches(4.5), Inches(5.5), Inches(0.4))
    stf = sol_title.text_frame
    stf.text = "✅ 해결 방향"
    stf.paragraphs[0].font.size = Pt(26)
    stf.paragraphs[0].font.bold = True
    stf.paragraphs[0].font.color.rgb = WHITE

    sol_items = [
        {"title": "단순 자동화 ❌", "color": WHITE},
        {"title": '"통제된 자율 조달" ✅', "color": WHITE},
        {"title": "", "color": WHITE},
        {"title": "• 근거 기반 제안", "color": WHITE},
        {"title": "  (리드타임·발주이력·생산 스케줄 종합)", "color": WHITE},
        {"title": "", "color": WHITE},
        {"title": "• 승인 게이트", "color": WHITE},
        {"title": "  (사람의 최종 검토 + Agent 자동 실행)", "color": WHITE}
    ]

    y_pos = 5.0
    for item in sol_items:
        s_box = slide.shapes.add_textbox(Inches(7.4), Inches(y_pos), Inches(5.3), Inches(0.25))
        stf = s_box.text_frame
        stf.text = item["title"]
        stf.paragraphs[0].font.size = Pt(16) if "❌" in item["title"] or "✅" in item["title"] else Pt(14)
        stf.paragraphs[0].font.bold = "❌" in item["title"] or "✅" in item["title"]
        stf.paragraphs[0].font.color.rgb = item["color"]
        y_pos += 0.25

def create_slide1_ideas(prs):
    """Slide 1: 아이디어 선정"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # 헤더
    header = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(1.5), AWS_DARK_BLUE)

    title = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.333), Inches(0.6))
    tf = title.text_frame
    tf.text = "부품 재고 지능형 발주 Agent"
    tf.paragraphs[0].font.size = Pt(48)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    subtitle = slide.shapes.add_textbox(Inches(0.5), Inches(0.9), Inches(12.333), Inches(0.4))
    stf = subtitle.text_frame
    stf.text = '"대화하며 발주하는 AI 구매 담당자"'
    stf.paragraphs[0].font.size = Pt(28)
    stf.paragraphs[0].font.italic = True
    stf.paragraphs[0].font.color.rgb = AWS_ORANGE
    stf.paragraphs[0].alignment = PP_ALIGN.CENTER

    team = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(12.333), Inches(0.3))
    team_tf = team.text_frame
    team_tf.text = "팀명: [팀명 입력]  |  팀원: [이름1, 이름2, 이름3]"
    team_tf.paragraphs[0].font.size = Pt(18)
    team_tf.paragraphs[0].font.color.rgb = DARK_GRAY
    team_tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # 왼쪽: 브레인스토밍
    left_bg = add_rounded_rect(slide, Inches(0.4), Inches(2.3), Inches(4.2), Inches(4.8), LIGHT_GRAY, AWS_LIGHT_BLUE, 2)

    brainstorm_title = slide.shapes.add_textbox(Inches(0.6), Inches(2.5), Inches(3.8), Inches(0.4))
    btf = brainstorm_title.text_frame
    btf.text = "💡 브레인스토밍 (7개)"
    btf.paragraphs[0].font.size = Pt(24)
    btf.paragraphs[0].font.bold = True
    btf.paragraphs[0].font.color.rgb = AWS_DARK_BLUE

    ideas = [
        "1. 설비 매뉴얼 챗봇",
        "2. 부품 재고 발주 Agent ⭐",
        "3. 불량품 이미지 분석",
        "4. 생산 일정 최적화",
        "5. 협력사 평가 자동화",
        "6. 안전 사고 예방",
        "7. 에너지 소비 최적화"
    ]

    y_pos = 3.0
    for i, idea in enumerate(ideas):
        idea_box = slide.shapes.add_textbox(Inches(0.8), Inches(y_pos), Inches(3.4), Inches(0.35))
        itf = idea_box.text_frame
        itf.text = idea
        itf.paragraphs[0].font.size = Pt(16)
        itf.paragraphs[0].font.color.rgb = AWS_DARK_BLUE if i == 1 else DARK_GRAY
        if i == 1:
            itf.paragraphs[0].font.bold = True
        y_pos += 0.5

    # 오른쪽: 비교표
    right_bg = add_rounded_rect(slide, Inches(4.8), Inches(2.3), Inches(8.1), Inches(3), WHITE, AWS_LIGHT_BLUE, 2)

    compare_title = slide.shapes.add_textbox(Inches(5), Inches(2.5), Inches(7.7), Inches(0.4))
    ctf = compare_title.text_frame
    ctf.text = "🎯 최종 3개 후보 비교"
    ctf.paragraphs[0].font.size = Pt(24)
    ctf.paragraphs[0].font.bold = True
    ctf.paragraphs[0].font.color.rgb = AWS_DARK_BLUE

    # 표
    rows, cols = 5, 4
    table = slide.shapes.add_table(rows, cols, Inches(5), Inches(3.1), Inches(7.7), Inches(2)).table

    table.columns[0].width = Inches(2)
    table.columns[1].width = Inches(1.9)
    table.columns[2].width = Inches(1.9)
    table.columns[3].width = Inches(1.9)

    headers = ["평가 기준", "설비 매뉴얼", "재고 발주 ⭐", "불량품 분석"]
    for col_idx, header in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.text = header
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(14)
            p.font.bold = True
            p.alignment = PP_ALIGN.CENTER
            p.font.color.rgb = WHITE
        cell.fill.solid()
        cell.fill.fore_color.rgb = AWS_ORANGE if col_idx == 2 else AWS_LIGHT_BLUE

    data = [
        ["현실성", "⭐⭐⭐", "⭐⭐⭐⭐⭐", "⭐⭐⭐"],
        ["완성 가능성", "80%", "90%", "60%"],
        ["AWS 활용도", "⭐⭐⭐", "⭐⭐⭐⭐⭐", "⭐⭐⭐⭐"],
        ["차별성", "⭐⭐⭐⭐", "⭐⭐⭐⭐⭐", "⭐⭐⭐⭐"]
    ]

    for row_idx, row_data in enumerate(data, start=1):
        for col_idx, cell_text in enumerate(row_data):
            cell = table.cell(row_idx, col_idx)
            cell.text = cell_text
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(13)
                p.alignment = PP_ALIGN.CENTER
                if col_idx == 0:
                    p.font.bold = True
                    p.font.color.rgb = AWS_DARK_BLUE
                else:
                    p.font.color.rgb = DARK_GRAY
            if col_idx == 2:
                cell.fill.solid()
                cell.fill.fore_color.rgb = YELLOW

    # 하단: 선택 이유
    bottom_bg = add_rounded_rect(slide, Inches(4.8), Inches(5.5), Inches(8.1), Inches(1.6), AWS_ORANGE)

    reason_title = slide.shapes.add_textbox(Inches(5), Inches(5.6), Inches(7.7), Inches(0.4))
    rtf = reason_title.text_frame
    rtf.text = "✅ 최종 선택 이유"
    rtf.paragraphs[0].font.size = Pt(26)
    rtf.paragraphs[0].font.bold = True
    rtf.paragraphs[0].font.color.rgb = WHITE

    reasons = [
        "✓ 경북 제조업의 실제 문제 해결 (수작업→자동화, 경험→근거, 분산→통합)",
        "✓ 검증된 효과 (AI 조달 평균 10% 비용 절감, 재고 비용 30% 절감)",
        "✓ 2일 안에 완성 가능 + 다양한 AWS 서비스 활용"
    ]

    y_pos = 6.1
    for reason in reasons:
        r_box = slide.shapes.add_textbox(Inches(5.2), Inches(y_pos), Inches(7.5), Inches(0.3))
        rtf = r_box.text_frame
        rtf.text = reason
        rtf.paragraphs[0].font.size = Pt(15)
        rtf.paragraphs[0].font.color.rgb = WHITE
        y_pos += 0.35

def create_slide2_system(prs):
    """Slide 2: 시스템 구조"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # 헤더
    header = add_rounded_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(1), AWS_DARK_BLUE)

    title = slide.shapes.add_textbox(Inches(0.5), Inches(0.25), Inches(12.333), Inches(0.5))
    tf = title.text_frame
    tf.text = "시스템 구조 & 개발 계획"
    tf.paragraphs[0].font.size = Pt(42)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # 왼쪽: 아키텍처
    arch_bg = add_rounded_rect(slide, Inches(0.4), Inches(1.3), Inches(6.3), Inches(5.9), LIGHT_GRAY, AWS_LIGHT_BLUE, 2)

    arch_title = slide.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(5.9), Inches(0.4))
    atf = arch_title.text_frame
    atf.text = "🏗️ 시스템 아키텍처"
    atf.paragraphs[0].font.size = Pt(24)
    atf.paragraphs[0].font.bold = True
    atf.paragraphs[0].font.color.rgb = AWS_DARK_BLUE

    components = [
        {"name": "사용자", "y": 2.1, "color": AWS_LIGHT_BLUE},
        {"name": "React Web\n(S3 + CloudFront)", "y": 2.7, "color": AWS_LIGHT_BLUE},
        {"name": "API Gateway", "y": 3.6, "color": AWS_LIGHT_BLUE},
        {"name": "Lambda (Router)", "y": 4.5, "color": AWS_LIGHT_BLUE},
        {"name": "Bedrock Agent\n재고/견적/발주/승인", "y": 5.4, "color": AWS_ORANGE},
    ]

    for comp in components:
        comp_box = add_rounded_rect(slide, Inches(2), Inches(comp["y"]), Inches(2.7), Inches(0.6), WHITE, comp["color"], 2)
        comp_text = slide.shapes.add_textbox(Inches(2.1), Inches(comp["y"] + 0.05), Inches(2.5), Inches(0.5))
        ctf = comp_text.text_frame
        ctf.text = comp["name"]
        ctf.paragraphs[0].font.size = Pt(13)
        ctf.paragraphs[0].font.bold = True
        ctf.paragraphs[0].font.color.rgb = comp["color"]
        ctf.paragraphs[0].alignment = PP_ALIGN.CENTER
        ctf.vertical_anchor = MSO_ANCHOR.MIDDLE

        if comp != components[-1]:
            arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(3.2), Inches(comp["y"] + 0.65), Inches(0.3), Inches(0.3))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = MEDIUM_GRAY
            arrow.line.fill.background()

    bottom_services = [
        {"name": "DynamoDB", "x": 1.2, "color": AWS_LIGHT_BLUE},
        {"name": "Step\nFunctions", "x": 2.7, "color": AWS_LIGHT_BLUE},
        {"name": "SES\n(Email)", "x": 4.2, "color": AWS_LIGHT_BLUE}
    ]

    for service in bottom_services:
        service_box = add_rounded_rect(slide, Inches(service["x"]), Inches(6.4), Inches(1.2), Inches(0.6), WHITE, service["color"], 2)
        service_text = slide.shapes.add_textbox(Inches(service["x"] + 0.1), Inches(6.45), Inches(1), Inches(0.5))
        stf = service_text.text_frame
        stf.text = service["name"]
        stf.paragraphs[0].font.size = Pt(11)
        stf.paragraphs[0].font.bold = True
        stf.paragraphs[0].font.color.rgb = service["color"]
        stf.paragraphs[0].alignment = PP_ALIGN.CENTER
        stf.vertical_anchor = MSO_ANCHOR.MIDDLE

    # 오른쪽 상단: 핵심 기능
    feature_bg = add_rounded_rect(slide, Inches(7), Inches(1.3), Inches(5.9), Inches(2.8), WHITE, AWS_ORANGE, 2)

    feature_title = slide.shapes.add_textbox(Inches(7.2), Inches(1.5), Inches(5.5), Inches(0.4))
    ftf = feature_title.text_frame
    ftf.text = "🎯 핵심 기능"
    ftf.paragraphs[0].font.size = Pt(24)
    ftf.paragraphs[0].font.bold = True
    ftf.paragraphs[0].font.color.rgb = AWS_ORANGE

    features = [
        "1️⃣ 지능형 재고 모니터링 (소진일 계산)",
        "2️⃣ 자동 견적 비교 (3개 공급사)",
        "3️⃣ Excel 발주서 + 이메일 발송",
        "4️⃣ 다단계 승인 워크플로 (금액별 분기)"
    ]

    y_pos = 2.1
    for feature in features:
        f_box = slide.shapes.add_textbox(Inches(7.4), Inches(y_pos), Inches(5.3), Inches(0.4))
        ftf = f_box.text_frame
        ftf.text = feature
        ftf.paragraphs[0].font.size = Pt(15)
        ftf.paragraphs[0].font.color.rgb = DARK_GRAY
        y_pos += 0.5

    # 오른쪽 하단: 개발 일정
    schedule_bg = add_rounded_rect(slide, Inches(7), Inches(4.3), Inches(5.9), Inches(2.9), LIGHT_GRAY, AWS_LIGHT_BLUE, 2)

    schedule_title = slide.shapes.add_textbox(Inches(7.2), Inches(4.5), Inches(5.5), Inches(0.4))
    stf = schedule_title.text_frame
    stf.text = "⏱️ 개발 일정 (2일)"
    stf.paragraphs[0].font.size = Pt(24)
    stf.paragraphs[0].font.bold = True
    stf.paragraphs[0].font.color.rgb = AWS_DARK_BLUE

    schedules = [
        {"title": "📅 Day 1 오후 (9h)", "items": ["DynamoDB + Lambda", "Bedrock Agent 구성", "Step Functions"]},
        {"title": "📅 Day 2 오전 (4h)", "items": ["React 프론트엔드", "S3 배포 + 테스트"]},
        {"title": "📅 Day 2 오후 (3h)", "items": ["발표 준비 + 리허설"]}
    ]

    y_pos = 5.1
    for sch in schedules:
        sch_title = slide.shapes.add_textbox(Inches(7.4), Inches(y_pos), Inches(5.3), Inches(0.3))
        stf = sch_title.text_frame
        stf.text = sch["title"]
        stf.paragraphs[0].font.size = Pt(15)
        stf.paragraphs[0].font.bold = True
        stf.paragraphs[0].font.color.rgb = AWS_DARK_BLUE

        y_pos += 0.3
        for item in sch["items"]:
            item_box = slide.shapes.add_textbox(Inches(7.6), Inches(y_pos), Inches(5.1), Inches(0.25))
            itf = item_box.text_frame
            itf.text = f"  ✓ {item}"
            itf.paragraphs[0].font.size = Pt(13)
            itf.paragraphs[0].font.color.rgb = DARK_GRAY
            y_pos += 0.25

        y_pos += 0.1

if __name__ == "__main__":
    try:
        create_presentation()
    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()
