from __future__ import annotations

import json
import posixpath
import re
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

from openpyxl import Workbook


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS_DIR = ROOT / "outputs"
SOURCE_WORKBOOK_PATH = Path(r"D:\xwechat_files\wxid_49pzbat2n29o22_bd9d\msg\file\2026-05\SQTP整理.xlsx")
MODULE_PATH = ROOT / "js" / "imported-sqtp-projects.js"
OUTPUT_WORKBOOK_PATH = OUTPUTS_DIR / f"SQTP资料分类结果_{datetime.now():%Y%m%d}.xlsx"

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "pkgrel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

THEME_RULES = {
    "学业能力提升": {
        "projectType": "学业支持与能力发展",
        "topicId": "topic-academic-growth",
        "topicTitle": "SQTP学业能力专题",
        "topicDescription": "聚焦表达训练、时间管理、阅读素养、生成式 AI 学习和信息辨识等能力提升类项目。",
        "conclusions": [
            "能力提升类项目适合把讲座、训练营、资料包和实践环节组合起来做成连续支持。",
            "这类成果最可复用的是课程结构、练习方法和活动组织模板。 ",
        ],
        "openQuestions": [
            "哪些训练内容适合沉淀成常驻资源包而不是一次性活动。",
            "如何补充长期效果追踪，判断能力提升是否可持续。",
        ],
        "nextDirections": [
            "补充训练资料、讲义和活动反馈表，形成可直接复用的能力提升工具包。",
            "把高频主题进一步拆成表达、时间管理、阅读、AI学习等子专题。",
        ],
    },
    "优秀文化传承": {
        "projectType": "文化传承与校园认同",
        "topicId": "topic-cultural-heritage",
        "topicTitle": "SQTP文化传承专题",
        "topicDescription": "整理地方文化、非遗传播、传统艺术体验等项目，关注青年文化理解与传播方式。",
        "conclusions": [
            "文化传承类项目往往通过体验式活动、讲述和展示来提高参与感。",
            "图文传播与线下体验结合时，成果更容易被后续团队接续使用。",
        ],
        "openQuestions": [
            "哪些内容最适合继续扩展成长期校园文化品牌活动。",
            "如何沉淀更标准的文化内容讲解与活动执行素材。",
        ],
        "nextDirections": [
            "补充活动脚本、视觉素材和讲解文案模板。",
            "继续把可复用的文化传播路径整理成专题方法卡。",
        ],
    },
    "知校爱校": {
        "projectType": "文化传承与校园认同",
        "topicId": "topic-cultural-heritage",
        "topicTitle": "SQTP文化传承专题",
        "topicDescription": "整理地方文化、非遗传播、传统艺术体验等项目，关注青年文化理解与传播方式。",
        "conclusions": [
            "文化传承类项目往往通过体验式活动、讲述和展示来提高参与感。",
            "图文传播与线下体验结合时，成果更容易被后续团队接续使用。",
        ],
        "openQuestions": [
            "哪些内容最适合继续扩展成长期校园文化品牌活动。",
            "如何沉淀更标准的文化内容讲解与活动执行素材。",
        ],
        "nextDirections": [
            "补充活动脚本、视觉素材和讲解文案模板。",
            "继续把可复用的文化传播路径整理成专题方法卡。",
        ],
    },
    "社会责任": {
        "projectType": "社会责任与公益实践",
        "topicId": "topic-social-impact",
        "topicTitle": "SQTP社会责任专题",
        "topicDescription": "覆盖公益、环保、急救、反诈、爱鸟等议题，强调社会参与和公共价值。",
        "conclusions": [
            "社会责任类项目通常同时包含认知科普与行动倡议两部分。",
            "跨平台传播和线下活动结合时，更容易形成可见影响力。",
        ],
        "openQuestions": [
            "哪些项目已经形成可持续运营的社群或活动机制。",
            "怎样记录更可量化的公益影响与行为改变。",
        ],
        "nextDirections": [
            "继续补充志愿者组织方式、活动物料和效果追踪模板。",
            "将反诈、急救、环保等高频议题拆成更细的专题资源包。",
        ],
    },
    "社会责任与情感传递": {
        "projectType": "社会责任与公益实践",
        "topicId": "topic-social-impact",
        "topicTitle": "SQTP社会责任专题",
        "topicDescription": "覆盖公益、环保、急救、反诈、爱鸟等议题，强调社会参与和公共价值。",
        "conclusions": [
            "社会责任类项目通常同时包含认知科普与行动倡议两部分。",
            "跨平台传播和线下活动结合时，更容易形成可见影响力。",
        ],
        "openQuestions": [
            "哪些项目已经形成可持续运营的社群或活动机制。",
            "怎样记录更可量化的公益影响与行为改变。",
        ],
        "nextDirections": [
            "继续补充志愿者组织方式、活动物料和效果追踪模板。",
            "将反诈、急救、环保等高频议题拆成更细的专题资源包。",
        ],
    },
    "社会责任与环保": {
        "projectType": "社会责任与公益实践",
        "topicId": "topic-social-impact",
        "topicTitle": "SQTP社会责任专题",
        "topicDescription": "覆盖公益、环保、急救、反诈、爱鸟等议题，强调社会参与和公共价值。",
        "conclusions": [
            "社会责任类项目通常同时包含认知科普与行动倡议两部分。",
            "跨平台传播和线下活动结合时，更容易形成可见影响力。",
        ],
        "openQuestions": [
            "哪些项目已经形成可持续运营的社群或活动机制。",
            "怎样记录更可量化的公益影响与行为改变。",
        ],
        "nextDirections": [
            "继续补充志愿者组织方式、活动物料和效果追踪模板。",
            "将反诈、急救、环保等高频议题拆成更细的专题资源包。",
        ],
    },
    "身心健康": {
        "projectType": "身心健康支持",
        "topicId": "topic-wellbeing",
        "topicTitle": "SQTP身心健康专题",
        "topicDescription": "围绕睡眠、饮食认知、心理帮扶等项目，关注大学生健康素养与支持路径。",
        "conclusions": [
            "健康类项目通常从调研、科普和行为建议三个层次组织成果。",
            "如果能补齐工具或自测材料，后续团队更容易直接复用。",
        ],
        "openQuestions": [
            "哪些健康议题更适合继续扩展为持续支持服务。",
            "现有成果中哪些建议已经经过更长期的使用验证。",
        ],
        "nextDirections": [
            "补充问卷、科普材料和行动建议卡，形成轻量健康资源包。",
            "继续细分睡眠、饮食、心理支持等子议题。",
        ],
    },
    "校园生活服务优化": {
        "projectType": "校园服务支持",
        "topicId": "topic-campus-service-sqtp",
        "topicTitle": "SQTP校园服务专题",
        "topicDescription": "聚焦校园雨伞、食堂、信息获取等服务体验优化项目。",
        "conclusions": [
            "校园服务类项目往往以场景问题为入口，适合沉淀调研结构和优化建议模板。",
            "真实服务场景中的执行细节比抽象方案更有复用价值。",
        ],
        "openQuestions": [
            "哪些建议已经进入实际执行或与校内部门形成联动。",
            "哪些项目还缺管理侧反馈与落地后评估。",
        ],
        "nextDirections": [
            "继续补充流程图、执行方案和服务反馈表。",
            "将典型项目整理成校园服务优化案例库。",
        ],
    },
    "校园服务优化": {
        "projectType": "校园服务支持",
        "topicId": "topic-campus-service-sqtp",
        "topicTitle": "SQTP校园服务专题",
        "topicDescription": "聚焦校园雨伞、食堂、信息获取等服务体验优化项目。",
        "conclusions": [
            "校园服务类项目往往以场景问题为入口，适合沉淀调研结构和优化建议模板。",
            "真实服务场景中的执行细节比抽象方案更有复用价值。",
        ],
        "openQuestions": [
            "哪些建议已经进入实际执行或与校内部门形成联动。",
            "哪些项目还缺管理侧反馈与落地后评估。",
        ],
        "nextDirections": [
            "继续补充流程图、执行方案和服务反馈表。",
            "将典型项目整理成校园服务优化案例库。",
        ],
    },
    "生活服务": {
        "projectType": "校园服务支持",
        "topicId": "topic-campus-service-sqtp",
        "topicTitle": "SQTP校园服务专题",
        "topicDescription": "聚焦校园雨伞、食堂、信息获取等服务体验优化项目。",
        "conclusions": [
            "校园服务类项目往往以场景问题为入口，适合沉淀调研结构和优化建议模板。",
            "真实服务场景中的执行细节比抽象方案更有复用价值。",
        ],
        "openQuestions": [
            "哪些建议已经进入实际执行或与校内部门形成联动。",
            "哪些项目还缺管理侧反馈与落地后评估。",
        ],
        "nextDirections": [
            "继续补充流程图、执行方案和服务反馈表。",
            "将典型项目整理成校园服务优化案例库。",
        ],
    },
    "科技创新": {
        "projectType": "科技创新实践",
        "topicId": "topic-innovation-sqtp",
        "topicTitle": "SQTP科技创新专题",
        "topicDescription": "收录与交通优化、小程序开发等相关的创新实践项目，强调技术能力与真实场景结合。",
        "conclusions": [
            "科技创新类项目的复用重点通常在方案结构、技术路线和落地场景。",
            "如果只保留宣传内容，后续团队很难真正继承技术经验。",
        ],
        "openQuestions": [
            "现有项目中哪些已经沉淀出原型、代码或技术文档。",
            "哪些创新项目可进一步与校园服务场景联动。",
        ],
        "nextDirections": [
            "优先补充技术方案、原型图、代码仓库和答辩材料链接。",
            "把创新项目与场景问题的对应关系整理得更清晰。",
        ],
    },
    "国际交流": {
        "projectType": "国际交流与适应",
        "topicId": "topic-global-exchange",
        "topicTitle": "SQTP国际交流专题",
        "topicDescription": "关注留学生适应与跨文化支持议题，帮助后续团队梳理国际化校园支持场景。",
        "conclusions": [
            "国际交流类项目更强调具体适应场景，而不是泛泛的交流倡议。",
            "饮食、信息获取、生活适应等议题适合沉淀成场景化指南。",
        ],
        "openQuestions": [
            "还有哪些高频跨文化适应痛点尚未被系统归档。",
            "哪些材料最适合做成面向留学生的长期支持资源。",
        ],
        "nextDirections": [
            "补充场景化指南、双语材料和使用反馈。",
            "继续拓展与国际生校园适应相关的专题归档。",
        ],
    },
    "生活能力提升": {
        "projectType": "生活能力与成长",
        "topicId": "topic-life-skills",
        "topicTitle": "SQTP生活能力专题",
        "topicDescription": "围绕理财、生活决策等议题，关注大学生日常能力与长期成长。",
        "conclusions": [
            "生活能力类项目和学业支持相邻，但更偏向个人决策与日常管理。",
            "案例、工具和情景化建议比单次宣传更有复用价值。",
        ],
        "openQuestions": [
            "哪些能力提升工具值得继续标准化沉淀。",
            "如何记录项目对实际生活决策的长期影响。",
        ],
        "nextDirections": [
            "补充工具模板、案例和行动建议卡。",
            "与学业支持类项目一起整理成成长能力资源区。",
        ],
    },
}

DOMAIN_COLLEGE_MAP = {
    "ee.zju.edu.cn": ("电气工程学院", "依据来源域名 ee.zju.edu.cn 判定为浙江大学电气工程学院。", "高"),
    "www.isee.zju.edu.cn": ("信息与电子工程学院", "依据来源域名 isee.zju.edu.cn 判定为浙江大学信息与电子工程学院。", "高"),
    "isee.zju.edu.cn": ("信息与电子工程学院", "依据来源域名 isee.zju.edu.cn 判定为浙江大学信息与电子工程学院。", "高"),
    "www.sis.zju.edu.cn": ("外国语学院", "依据来源域名 sis.zju.edu.cn 判定为浙江大学外国语学院。", "高"),
    "sis.zju.edu.cn": ("外国语学院", "依据来源域名 sis.zju.edu.cn 判定为浙江大学外国语学院。", "高"),
    "yunfeng.zju.edu.cn": ("求是学院云峰学园", "依据来源域名 yunfeng.zju.edu.cn 判定为浙江大学求是学院云峰学园。", "高"),
}


def compact(value: object | None) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def col_to_index(col: str) -> int:
    number = 0
    for char in col:
        if char.isalpha():
            number = number * 26 + (ord(char.upper()) - 64)
    return number


def normalize_xl_target(target: str) -> str:
    target = target.replace("\\", "/")
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join("xl", target))


def cell_value(cell: ET.Element, shared_strings: list[str]) -> str:
    cell_type = cell.attrib.get("t")
    value_node = cell.find("main:v", NS)
    if cell_type == "s" and value_node is not None and value_node.text is not None:
        return shared_strings[int(value_node.text)]
    if cell_type == "inlineStr":
        return "".join(text.text or "" for text in cell.findall(".//main:t", NS))
    if value_node is not None and value_node.text is not None:
        return value_node.text
    return ""


def read_sqtp_rows() -> list[dict[str, str]]:
    with zipfile.ZipFile(SOURCE_WORKBOOK_PATH) as archive:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared_root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for si in shared_root.findall("main:si", NS):
                shared_strings.append("".join(text.text or "" for text in si.findall(".//main:t", NS)))

        workbook_root = ET.fromstring(archive.read("xl/workbook.xml"))
        rel_root = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        rel_map = {
            rel.attrib["Id"]: normalize_xl_target(rel.attrib["Target"])
            for rel in rel_root.findall("pkgrel:Relationship", NS)
        }

        first_sheet = workbook_root.findall("main:sheets/main:sheet", NS)[0]
        sheet_rid = first_sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
        sheet_root = ET.fromstring(archive.read(rel_map[sheet_rid]))

        rows: list[list[str]] = []
        for row in sheet_root.findall("main:sheetData/main:row", NS):
            cells: dict[int, str] = {}
            for cell in row.findall("main:c", NS):
                match = re.match(r"([A-Z]+)(\d+)", cell.attrib.get("r", ""))
                if not match:
                    continue
                col_idx = col_to_index(match.group(1))
                cells[col_idx] = compact(cell_value(cell, shared_strings))

            max_col = max(cells.keys(), default=0)
            rows.append([cells.get(index, "") for index in range(1, max_col + 1)])

    header = rows[0]
    return [dict(zip(header, row)) for row in rows[1:] if any(compact(value) for value in row)]


def map_rule(theme: str) -> dict[str, object]:
    return THEME_RULES.get(
        theme,
        {
            "projectType": "学生支持资源",
            "topicId": "topic-peer-support",
            "topicTitle": "学生支持资源专题",
            "topicDescription": "用于收纳暂未细分到独立专题的支持类项目。",
            "conclusions": ["这类项目适合继续补充资料后再做更细分专题。"],
            "openQuestions": ["后续是否需要从中拆出新的专题。"],
            "nextDirections": ["继续补充原始资料，再决定是否单独归档。"],
        },
    )


def infer_methods(content: str, purpose: str, source: str) -> str:
    text = " ".join(filter(None, [content, purpose, source]))
    methods: list[str] = []
    if "调研" in text or "调查" in text:
        methods.append("调研分析")
    if any(keyword in text for keyword in ["讲座", "培训", "训练营", "分享会", "宣讲"]):
        methods.append("专题培训")
    if any(keyword in text for keyword in ["体验", "活动", "实践", "营"]):
        methods.append("活动组织")
    if any(keyword in text for keyword in ["设计", "开发", "方案", "原型", "策略"]):
        methods.append("方案设计")
    if any(keyword in text for keyword in ["宣传", "推送", "公众号", "多平台"]):
        methods.append("传播推广")
    if not methods:
        methods.append("项目策划与执行")
    return "、".join(dict.fromkeys(methods))


def infer_reusable(source: str, theme: str, link: str) -> list[str]:
    reusable = [f"{source}案例", f"{theme}活动思路"]
    domain = urlparse(link).netloc
    if "mp.weixin.qq.com" in domain:
        reusable.append("公众号原文链接")
    else:
        reusable.append("校内网页链接")
    return reusable


def infer_suitable(project_type: str) -> list[str]:
    mapping = {
        "学业支持与能力发展": ["适合做学习支持与训练营的团队", "想沉淀讲座、课程和方法包的团队"],
        "文化传承与校园认同": ["适合做校园文化与非遗传播的团队", "希望把体验活动沉淀成长期品牌的团队"],
        "社会责任与公益实践": ["适合公益、环保、反诈、急救等社会责任类团队", "希望继续拓展公共议题传播的团队"],
        "身心健康支持": ["适合睡眠、饮食、心理支持等健康议题团队", "需要沉淀健康科普与支持入口的团队"],
        "校园服务支持": ["适合围绕校园空间和服务优化继续推进的团队", "需要借鉴调研与落地建议模板的团队"],
        "科技创新实践": ["适合技术应用与创新训练类团队", "希望把技术方案接到真实校园场景中的团队"],
        "国际交流与适应": ["适合国际生支持与跨文化交流团队", "关注校园国际化适应问题的团队"],
        "生活能力与成长": ["适合理财、生活决策、成长能力培养团队", "需要场景化能力提升案例的团队"],
    }
    return mapping.get(project_type, ["适合继续补充支持资源的团队", "可作为后续专题扩展参考"])


def infer_result_format(source: str, link: str) -> list[str]:
    domain = urlparse(link).netloc
    primary = "公众号推文" if "mp.weixin.qq.com" in domain else "校内网页"
    return [primary, source]


def infer_college(title: str, period: str, link: str) -> tuple[str, str, str]:
    domain = urlparse(link).netloc
    if domain in DOMAIN_COLLEGE_MAP:
        return DOMAIN_COLLEGE_MAP[domain]

    if domain == "mp.weixin.qq.com" and period == "2024-2025学年":
        return (
            "求是学院云峰学园",
            "同一工作簿内 2024-2025 学年项目中已有多条 yunfeng.zju.edu.cn 官方页面来源，且同批记录均为该学年 SQTP 宣传稿，暂按求是学院云峰学园归档。",
            "中",
        )

    if domain == "mp.weixin.qq.com" and "雨伞" in title and period == "2017-2018学年":
        return (
            "外国语学院",
            "同一学年存在同主题项目并指向 sis.zju.edu.cn 页面，暂按外国语学院归档。",
            "中",
        )

    return ("待补充", "当前仅保留原始链接，暂未找到足够的学院线索。", "低")


def slugify(sequence: str, title: str) -> str:
    short_title = re.sub(r"[^a-zA-Z0-9]+", "-", title.lower()).strip("-")
    if short_title:
        return f"sqtp-{sequence}-{short_title[:36]}"
    return f"sqtp-{sequence}"


def build_sqtp_data() -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, str]]]:
    rows = read_sqtp_rows()
    projects: list[dict[str, object]] = []
    topic_index: dict[str, dict[str, object]] = {}
    classified_rows: list[dict[str, str]] = []

    for row in rows:
        title = compact(row.get("项目名称"))
        period = compact(row.get("时间")) or "时间待补充"
        theme = compact(row.get("主题"))
        source = compact(row.get("来源")) or "活动记录"
        content = compact(row.get("主要内容"))
        purpose = compact(row.get("主要目的"))
        link = compact(row.get("链接"))
        sequence = compact(row.get("序号")) or str(len(projects) + 1)
        college, college_basis, college_confidence = infer_college(title, period, link)

        rule = map_rule(theme)
        project_type = str(rule["projectType"])
        topic_id = str(rule["topicId"])
        topic_title = str(rule["topicTitle"])
        confidence = "高" if theme in THEME_RULES else "中"
        classification_basis = f"按原表主题“{theme}”映射到“{project_type} / {topic_title}”；学院字段补全依据：{college_basis}"
        notes = f"链接已保留原始来源，可继续补充报告、PPT、材料包等附件。学院判断置信度：{college_confidence}。"

        topic_index.setdefault(
            topic_id,
            {
                "id": topic_id,
                "title": topic_title,
                "description": str(rule["topicDescription"]),
                "relatedProjects": [],
                "conclusions": list(rule["conclusions"]),
                "openQuestions": list(rule["openQuestions"]),
                "nextDirections": list(rule["nextDirections"]),
            },
        )

        project_id = slugify(sequence, title)
        topic_index[topic_id]["relatedProjects"].append(project_id)

        source_label = "公众号原文" if "mp.weixin.qq.com" in urlparse(link).netloc else "校内网页"
        summary_source = content or purpose or title
        summary = summary_source[:72] + ("..." if len(summary_source) > 72 else "")

        projects.append(
            {
                "id": project_id,
                "title": title,
                "period": period,
                "college": college,
                "projectType": project_type,
                "resultFormat": infer_result_format(source, link),
                "summary": summary,
                "tags": [tag for tag in dict.fromkeys([project_type, theme, source]) if tag],
                "reusableContent": infer_reusable(source, theme, link),
                "abstract": f"该 SQTP 项目当前依据队友整理的项目清单归档，保留了“{title}”的主题、来源、核心内容、主要目的和原始链接，方便后续团队快速了解项目做法。",
                "problemSolved": purpose or f"围绕“{theme}”主题形成可追溯的项目案例与活动记录。",
                "methods": infer_methods(content, purpose, source),
                "outcomes": f"当前已接入 {source} 类型成果，并保留原始链接作为项目追溯入口。",
                "limitations": "当前主要收录项目简介与链接，尚未系统补齐初设报告、答辩材料、活动照片、问卷与附件。",
                "nextAction": "后续可继续补充报告、PPT、数据、问卷、照片和可复用模板，完善项目归档完整度。",
                "sourceLinks": [{"label": source_label, "url": link}],
                "suitableFor": infer_suitable(project_type),
                "reuseNotes": [
                    "适合作为 SQTP 选题、活动组织和传播方式参考。",
                    "如果要用于系统归档，建议继续补充项目过程材料与最终成果附件。",
                    notes,
                ],
                "topicIds": [topic_id],
            }
        )

        classified_rows.append(
            {
                "序号": sequence,
                "项目名称": title,
                "时间": period,
                "原主题": theme,
                "来源": source,
                "主要内容": content,
                "主要目的": purpose,
                "链接": link,
                "学院": college,
                "归档项目类型": project_type,
                "归档专题": topic_title,
                "成果形式": " / ".join(infer_result_format(source, link)),
                "分类依据": classification_basis,
                "置信度": confidence,
                "备注": notes,
            }
        )

    topics = list(topic_index.values())
    topics.sort(key=lambda item: item["title"])
    return projects, topics, classified_rows


def write_output_workbook(rows: list[dict[str, str]]) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "SQTP分类结果"

    headers = [
        "序号",
        "项目名称",
        "时间",
        "原主题",
        "来源",
        "主要内容",
        "主要目的",
        "链接",
        "学院",
        "归档项目类型",
        "归档专题",
        "成果形式",
        "分类依据",
        "置信度",
        "备注",
    ]
    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(header, "") for header in headers])

    widths = {
        "A": 8,
        "B": 36,
        "C": 16,
        "D": 22,
        "E": 16,
        "F": 56,
        "G": 40,
        "H": 44,
        "I": 24,
        "J": 24,
        "K": 24,
        "L": 42,
        "M": 10,
        "N": 34,
    }
    for column, width in widths.items():
        sheet.column_dimensions[column].width = width

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    workbook.save(OUTPUT_WORKBOOK_PATH)


def write_module(projects: list[dict[str, object]], topics: list[dict[str, object]]) -> None:
    payload = (
        "export const importedSqtpProjects = "
        + json.dumps(projects, ensure_ascii=False, indent=2)
        + ";\n\nexport const importedSqtpTopics = "
        + json.dumps(topics, ensure_ascii=False, indent=2)
        + ";\n"
    )
    MODULE_PATH.write_text(payload, encoding="utf-8")


def main() -> None:
    projects, topics, rows = build_sqtp_data()
    write_output_workbook(rows)
    write_module(projects, topics)
    theme_counts = Counter(row["归档专题"] for row in rows)
    print(f"source={SOURCE_WORKBOOK_PATH}")
    print(f"generated_module={MODULE_PATH}")
    print(f"generated_workbook={OUTPUT_WORKBOOK_PATH}")
    print(f"project_count={len(projects)}")
    print("topic_counts=" + json.dumps(theme_counts, ensure_ascii=False))


if __name__ == "__main__":
    main()
