from __future__ import annotations

import json
import re
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / "outputs"
WORKBOOK_PATH = next(OUTPUTS_DIR.glob("NSEP*.xlsx"))
IMPORTED_MODULE_PATH = ROOT / "js" / "imported-projects.js"

TOPIC_ID_MAP = {
    "心理支持专题": "topic-mental",
    "朋辈辅学专题": "topic-peer-support",
    "校园流程优化专题": "topic-campus-process",
    "新生指南专题": "topic-freshman",
}

SPECIAL_IDS = {
    11: "wechat-materials-extra-promo",
    12: "wechat-materials-extra-summary",
    33: "wechat-campus-safety-extra-promo",
    34: "wechat-campus-safety-extra-summary",
}

LOW_CONFIDENCE_NOTES = {
    11: "二次核查后仍无法在未登录环境读取原文标题，暂按同项目补充推广稿保留，建议后续人工补录原标题。",
    12: "二次核查后仍无法在未登录环境读取原文标题，暂按同项目活动总结稿保留，建议后续人工补录原标题。",
    33: "二次核查后仍无法在未登录环境读取原文标题，暂按“校园安全守护者”项目补充推广稿保留，建议后续人工补录原标题。",
    34: "二次核查后仍无法在未登录环境读取原文标题，暂按“校园安全守护者”项目总结稿保留，建议后续人工补录原标题。",
}


def compact(value: object | None) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def infer_methods(content: str, activity_form: str, data_type: str) -> str:
    text = " ".join(filter(None, [content, activity_form, data_type]))
    methods: list[str] = []
    if "问卷" in text:
        methods.append("问卷调研")
    if "访谈" in text:
        methods.append("访谈整理")
    if any(keyword in text for keyword in ["工作坊", "讲堂", "分享会"]):
        methods.append("线下工作坊")
    if "打卡" in text:
        methods.append("打卡活动设计")
    if any(keyword in text for keyword in ["竞赛", "大赛", "征集"]):
        methods.append("主题征集与竞赛")
    if any(keyword in text for keyword in ["推文", "科普"]):
        methods.append("推文传播")
    if not methods:
        methods.append("活动策划与推文整理")
    return "、".join(dict.fromkeys(methods))


def infer_reusable(activity_form: str, data_type: str) -> list[str]:
    reusable = ["公众号推文链接"]
    if data_type:
        reusable.append(f"{data_type}案例")
    if activity_form:
        reusable.append(f"{activity_form}活动思路")
    return reusable


def infer_suitable(project_type: str, topic_name: str) -> list[str]:
    if project_type == "校园流程优化":
        return ["校园流程优化类团队", "希望继续补充制度或空间改进的团队"]
    if project_type == "新生适应支持":
        return ["新生支持类团队", "学园适应与转型相关团队"]
    if project_type == "校园服务支持":
        return ["校园服务支持类团队", "安全与公共服务议题团队"]
    if topic_name == "心理支持专题":
        return ["心理支持类团队", "关注情绪、专注力和社交状态的团队"]
    return ["学生支持资源类团队", "适合继续沉淀活动经验和资料入口的团队"]


def build_projects() -> list[dict[str, object]]:
    workbook = load_workbook(WORKBOOK_PATH)
    sheet = workbook["Sheet1"]

    for row, note in LOW_CONFIDENCE_NOTES.items():
        sheet.cell(row=row, column=15).value = note

    projects: list[dict[str, object]] = []
    for row in range(2, sheet.max_row + 1):
        source_url = compact(sheet.cell(row=row, column=7).value)
        archived_title = compact(sheet.cell(row=row, column=8).value)
        if not source_url or not archived_title:
            continue

        original_title = compact(sheet.cell(row=row, column=1).value)
        year = sheet.cell(row=row, column=2).value
        activity_form = compact(sheet.cell(row=row, column=3).value)
        main_content = compact(sheet.cell(row=row, column=4).value)
        source = compact(sheet.cell(row=row, column=5).value) or "公众号资料"
        data_type = compact(sheet.cell(row=row, column=6).value) or "推文"
        project_type = compact(sheet.cell(row=row, column=10).value) or "学生支持资源"
        topic_name = compact(sheet.cell(row=row, column=11).value)
        result_format_text = compact(sheet.cell(row=row, column=12).value) or "推文"
        classification_basis = compact(sheet.cell(row=row, column=13).value)
        confidence = compact(sheet.cell(row=row, column=14).value) or "中"
        note = compact(sheet.cell(row=row, column=15).value)

        period = f"{int(year)}年" if isinstance(year, (int, float)) else "年份待补充"
        result_format = [part.strip() for part in result_format_text.split("/") if part.strip()] or ["推文"]
        summary_source = main_content or f"已整理 {source} 中与 {archived_title} 相关的 {data_type} 资料。"
        summary = summary_source[:72] + ("..." if len(summary_source) > 72 else "")
        topic_tag = topic_name.replace("专题", "") if topic_name else ""
        tags = [tag for tag in dict.fromkeys([project_type, topic_tag, activity_form or "形式待补充", data_type]) if tag]

        display_title = original_title or archived_title
        if not original_title and data_type:
            display_title = f"{archived_title}：{data_type}"

        projects.append(
            {
                "id": SPECIAL_IDS.get(row, f"wechat-row-{row:02d}"),
                "title": display_title,
                "period": period,
                "college": "待补充",
                "projectType": project_type,
                "resultFormat": result_format,
                "summary": summary,
                "tags": tags,
                "reusableContent": infer_reusable(activity_form, data_type),
                "abstract": f"该条目依据组员整理的公众号资料归档，当前主要保留 {source} 中与“{archived_title}”相关的 {data_type} 内容，便于后续团队快速追溯项目活动与传播记录。",
                "problemSolved": classification_basis or "帮助后续团队快速判断该条目与哪个 NSEP 项目议题最相关。",
                "methods": infer_methods(main_content, activity_form, data_type),
                "outcomes": f"当前已归档 {source} 的 {data_type} 资料，可作为该项目活动与传播记录的入口。",
                "limitations": "目前主要接入公众号推文资料，尚未同步补齐结项报告、附件、原始问卷等完整档案。",
                "nextAction": "后续团队可继续补充项目报告、问卷、PPT、照片和可直接复用的模板材料，完善标准化归档。",
                "sourceLinks": [{"label": "公众号原文", "url": source_url}],
                "suitableFor": infer_suitable(project_type, topic_name),
                "reuseNotes": [
                    "适合作为活动设计、传播方式和选题方向参考。",
                    "如果用于正式归档，建议继续补充结项材料和可复用附件。",
                    note or f"当前分类置信度为{confidence}，后续可继续人工校对。",
                ],
                "topicIds": [TOPIC_ID_MAP[topic_name]] if topic_name in TOPIC_ID_MAP else [],
            }
        )

    workbook.save(WORKBOOK_PATH)
    return projects


def main() -> None:
    projects = build_projects()
    IMPORTED_MODULE_PATH.write_text(
        "export const importedProjects = " + json.dumps(projects, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"generated={IMPORTED_MODULE_PATH}")
    print(f"count={len(projects)}")


if __name__ == "__main__":
    main()
