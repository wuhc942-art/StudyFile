from __future__ import annotations


FAMILIES = {
    "coverlay": {
        "name": "\u8986\u76d6\u819c / Coverlay",
        "keywords": ["\u4fdd\u62a4\u7ebf\u8def", "\u7edd\u7f18", "\u9632\u6c27\u5316", "\u5f00\u7a97", "\u8986\u76d6", "\u6ea2\u80f6", "\u6d41\u80f6", "coverlay", "cvl"],
        "why": "\u5ba2\u6237\u91cd\u70b9\u5728\u4fdd\u62a4\u7ebf\u8def\u3001\u7edd\u7f18\u6216\u5f00\u7a97\u8986\u76d6\uff0c\u4f18\u5148\u5224\u65ad\u8986\u76d6\u819c / CVL\u3002",
        "questions": [
            "PI\u539a\u5ea6\u548c\u80f6\u539a\u8981\u6c42\u662f\u591a\u5c11\uff1f",
            "\u5f00\u7a97\u5c3a\u5bf8\u548c\u5bf9\u4f4d\u516c\u5dee\u662f\u591a\u5c11\uff1f",
            "\u538b\u5408\u540e\u662f\u5426\u8981\u6c42\u4f4e\u6ea2\u80f6\uff1f",
        ],
        "risks": ["\u786e\u8ba4\u8986\u76d6\u819c\u80f6\u7cfb\u3001\u5f00\u7a97\u504f\u4f4d\u3001\u6ea2\u80f6\u548c\u8010\u710a\u6027\u3002"],
        "terms": ["\u8986\u76d6\u819c", "Coverlay", "CVL", "\u4f4e\u6ea2\u80f6"],
        "topics": ["\u8986\u76d6\u819c\u7ed3\u6784", "PI\u819c+\u80f6\u5c42", "\u5f00\u7a97\u4e0e\u538b\u5408"],
        "docs": ["TDS", "MSDS", "RoHS", "SGS"],
    },
    "stiffener": {
        "name": "PI\u8865\u5f3a / Stiffener",
        "keywords": ["\u8865\u5f3a", "\u8fde\u63a5\u5668", "\u91d1\u624b\u6307", "\u63d2\u62d4", "\u710a\u76d8\u652f\u6491", "\u786c\u5ea6", "\u8865\u5f3a\u8131\u843d", "stiffener", "\u7fd8\u8d77\u6765"],
        "why": "\u5ba2\u6237\u91cd\u70b9\u5728\u5c40\u90e8\u673a\u68b0\u652f\u6491\u6216\u63d2\u62d4\u533a\u57df\u53ef\u9760\u6027\uff0c\u4f18\u5148\u5224\u65ad\u8865\u5f3a\u6750\u6599\u3002",
        "questions": [
            "\u8865\u5f3a\u4f4d\u7f6e\u662f\u8fde\u63a5\u5668\u3001\u710a\u76d8\u8fd8\u662f\u91d1\u624b\u6307\uff1f",
            "\u8865\u5f3a\u6750\u6599\u662fPI\u3001FR4\u8fd8\u662f\u94a2\u7247\uff1f",
            "\u538b\u5408\u6e29\u5ea6\u3001\u538b\u529b\u3001\u65f6\u95f4\u548c\u8868\u9762\u5904\u7406\u6761\u4ef6\u662f\u4ec0\u4e48\uff1f",
        ],
        "risks": ["\u786e\u8ba4\u8865\u5f3a\u8131\u843d\u662f\u5426\u6765\u81ea\u80f6\u819c\u3001\u538b\u5408\u6761\u4ef6\u3001\u8868\u9762\u5904\u7406\u6216\u539a\u5ea6\u5339\u914d\u3002"],
        "terms": ["\u8865\u5f3a\u7247", "PI stiffener", "FR4\u8865\u5f3a", "\u94a2\u7247\u8865\u5f3a"],
        "topics": ["PI\u8865\u5f3a", "\u5c40\u90e8\u786c\u5ea6", "\u8d34\u5408\u4f4d\u7f6e"],
        "docs": ["TDS", "RoHS", "SGS"],
    },
    "adhesive": {
        "name": "\u7eaf\u80f6 / Bonding Sheet",
        "keywords": ["\u7c98\u7ed3", "\u5c42\u95f4", "\u8d34\u5408", "\u538b\u5408", "\u7eaf\u80f6", "bonding", "bondply", "sheet adhesive", "\u8131\u843d"],
        "why": "\u5ba2\u6237\u91cd\u70b9\u5728\u5c42\u95f4\u7c98\u7ed3\u3001\u8d34\u8865\u5f3a\u6216\u538b\u5408\u53ef\u9760\u6027\uff0c\u4f18\u5148\u5224\u65ad\u7eaf\u80f6 / Bonding Sheet\u3002",
        "questions": [
            "\u7528\u4e8e\u5c42\u95f4\u7c98\u7ed3\u8fd8\u662f\u8d34\u8865\u5f3a\uff1f",
            "\u8981\u6c42\u73af\u6c27\u80f6\u8fd8\u662f\u4e19\u70ef\u9178\u80f6\uff1f",
            "\u538b\u5408\u6e29\u5ea6\u3001\u538b\u529b\u3001\u65f6\u95f4\u548c\u6d41\u80f6\u63a7\u5236\u8981\u6c42\u662f\u4ec0\u4e48\uff1f",
        ],
        "risks": ["\u786e\u8ba4\u8d77\u6ce1\u3001\u5206\u5c42\u3001\u538b\u4e0d\u5b9e\u3001\u6ea2\u80f6\u662f\u5426\u4e0e\u80f6\u7cfb\u548c\u538b\u5408\u7a97\u53e3\u76f8\u5173\u3002"],
        "terms": ["\u7eaf\u80f6", "Bonding Sheet", "Bondply", "Sheet Adhesive"],
        "topics": ["\u73af\u6c27\u80f6", "\u4e19\u70ef\u9178\u80f6", "\u538b\u5408\u7a97\u53e3"],
        "docs": ["TDS", "MSDS", "RoHS"],
    },
    "fccl": {
        "name": "FCCL / \u57fa\u6750",
        "keywords": ["\u57fa\u6750", "\u94dc\u7b94", "fccl", "\u65e0\u80f6", "\u5c3a\u5bf8\u7a33\u5b9a", "\u52a8\u6001\u5f2f\u6298", "\u5f2f\u6298\u65ad\u7ebf", "ra\u94dc", "ed\u94dc"],
        "why": "\u5ba2\u6237\u91cd\u70b9\u5728\u52a8\u6001\u5f2f\u6298\u3001\u5c3a\u5bf8\u7a33\u5b9a\u6216\u7ebf\u8def\u57fa\u6750\u53ef\u9760\u6027\uff0c\u4f18\u5148\u5224\u65adFCCL / \u57fa\u6750\u3002",
        "questions": [
            "\u9759\u6001\u5f2f\u6298\u8fd8\u662f\u52a8\u6001\u5f2f\u6298\uff1f\u5f2f\u6298\u6b21\u6570\u548c\u534a\u5f84\u662f\u591a\u5c11\uff1f",
            "\u94dc\u7b94\u8981\u6c42RA\u94dc\u8fd8\u662fED\u94dc\uff1f",
            "\u662f\u5426\u8981\u6c42\u65e0\u80f6\u57fa\u6750\u548c\u9ad8\u5c3a\u5bf8\u7a33\u5b9a\u6027\uff1f",
        ],
        "risks": ["\u786e\u8ba4\u603b\u539a\u5ea6\u3001\u94dc\u7b94\u7c7b\u578b\u3001\u5f2f\u6298\u534a\u5f84\u548c\u4e2d\u6027\u5c42\u8bbe\u8ba1\u3002"],
        "terms": ["FCCL", "\u65e0\u80f6\u57fa\u6750", "2L FCCL", "3L FCCL", "RA\u94dc"],
        "topics": ["2L/3L FCCL", "Adhesiveless FCCL", "\u52a8\u6001\u5f2f\u6298"],
        "docs": ["TDS", "RoHS", "IPC\u76f8\u5173\u8d44\u6599"],
    },
}

PROBLEM_RISKS = {
    "\u8d77\u6ce1": "\u8d77\u6ce1\u5e38\u4e0e\u538b\u5408\u6392\u6c14\u3001\u80f6\u7cfb\u3001\u542b\u6c34\u7387\u548c\u5de5\u827a\u7a97\u53e3\u76f8\u5173\u3002",
    "\u5206\u5c42": "\u5206\u5c42\u9700\u8981\u786e\u8ba4\u5265\u79bb\u5f3a\u5ea6\u3001\u8868\u9762\u5904\u7406\u3001\u80f6\u5c42\u548c\u538b\u5408\u6761\u4ef6\u3002",
    "\u538b\u4e0d\u5b9e": "\u538b\u4e0d\u5b9e\u9700\u8981\u786e\u8ba4\u6e29\u5ea6\u3001\u538b\u529b\u3001\u65f6\u95f4\u3001\u53e0\u6784\u548c\u6750\u6599\u6d41\u52a8\u6027\u3002",
    "\u6ea2\u80f6": "\u6ea2\u80f6\u9700\u8981\u786e\u8ba4\u80f6\u539a\u3001\u5f00\u7a97\u3001\u538b\u5408\u7a97\u53e3\u548c\u4f4e\u6d41\u80f6\u7b49\u7ea7\u3002",
    "\u6d41\u80f6": "\u6d41\u80f6\u9700\u8981\u786e\u8ba4\u80f6\u7cfb\u3001\u80f6\u539a\u3001\u5f00\u7a97\u8bbe\u8ba1\u548c\u538b\u5408\u6761\u4ef6\u3002",
    "\u8865\u5f3a\u8131\u843d": "\u8865\u5f3a\u8131\u843d\u9700\u8981\u540c\u65f6\u68c0\u67e5\u8865\u5f3a\u6750\u6599\u3001\u7eaf\u80f6/\u80f6\u5c42\u3001\u8868\u9762\u5904\u7406\u548c\u538b\u5408\u6761\u4ef6\u3002",
    "\u5f2f\u6298\u65ad\u7ebf": "\u5f2f\u6298\u65ad\u7ebf\u9700\u8981\u68c0\u67e5FCCL\u3001\u94dc\u7b94\u7c7b\u578b\u3001\u603b\u539a\u5ea6\u3001\u5f2f\u6298\u534a\u5f84\u548c\u7ebf\u8def\u8bbe\u8ba1\u3002",
}

UNCLEAR_QUESTIONS = [
    "\u5ba2\u6237\u8fd9\u4e2a\u95ee\u9898\u53d1\u751f\u5728\u57fa\u6750\u3001\u8986\u76d6\u819c\u3001\u7eaf\u80f6\u8fd8\u662f\u8865\u5f3a\u4f4d\u7f6e\uff1f",
    "\u5ba2\u6237\u7684\u5e94\u7528\u662f\u9759\u6001\u5f2f\u6298\u3001\u52a8\u6001\u5f2f\u6298\u3001\u8fde\u63a5\u5668\u63d2\u62d4\u8fd8\u662f\u666e\u901a\u4fdd\u62a4\uff1f",
    "\u76ee\u524d\u4f7f\u7528\u7684\u6750\u6599\u7ed3\u6784\u548c\u538b\u5408\u6761\u4ef6\u662f\u4ec0\u4e48\uff1f",
]

PRESETS = {
    "intents": ["\u52a8\u6001\u5f2f\u6298", "\u9759\u6001\u5f2f\u6298", "\u4fdd\u62a4\u7ebf\u8def", "\u8d34\u8865\u5f3a", "\u5c42\u95f4\u7c98\u7ed3", "\u8010\u9ad8\u6e29"],
    "problems": ["\u8d77\u6ce1", "\u5206\u5c42", "\u6ea2\u80f6", "\u8865\u5f3a\u8131\u843d", "\u5f2f\u6298\u65ad\u7ebf", "\u5f00\u7a97\u504f\u4f4d"],
}


def advice_presets() -> dict:
    return PRESETS


def _contains(text: str, keyword: str) -> bool:
    return keyword.lower() in text.lower()


def advise_material(text: str) -> dict:
    source = str(text or "").strip()
    if not source:
        return {
            "query": source,
            "primary_family": "\u5f85\u5224\u65ad",
            "secondary_families": [],
            "score": 0,
            "why": "\u8bf7\u63cf\u8ff0\u5ba2\u6237\u5e94\u7528\u3001\u6750\u6599\u7528\u9014\u6216\u95ee\u9898\u73b0\u8c61\uff0c\u4f8b\u5982\u4fdd\u62a4\u7ebf\u8def\u3001\u8d34\u8865\u5f3a\u3001\u5c42\u95f4\u7c98\u7ed3\u3001\u52a8\u6001\u5f2f\u6298\u3001\u6ea2\u80f6\u6216\u5206\u5c42\u3002",
            "questions": [
                "\u5ba2\u6237\u4ea7\u54c1\u5e94\u7528\u662f\u4ec0\u4e48\uff1f",
                "\u5f53\u524d\u9047\u5230\u7684\u95ee\u9898\u73b0\u8c61\u662f\u4ec0\u4e48\uff1f",
                "\u9700\u8981\u4fdd\u62a4\u3001\u7c98\u7ed3\u3001\u8865\u5f3a\u8fd8\u662f\u9009\u62e9\u57fa\u6750\uff1f",
            ],
            "risk_checks": [],
            "search_terms": [],
            "learning_topics": ["FPC\u6750\u6599\u4f53\u7cfb"],
            "document_needs": [],
            "matches": [],
        }

    scored = []
    for key, family in FAMILIES.items():
        score = sum(1 for keyword in family["keywords"] if _contains(source, keyword))
        if score:
            scored.append((score, key, family))

    problem_risks = [risk for keyword, risk in PROBLEM_RISKS.items() if _contains(source, keyword)]
    if not scored:
        return {
            "query": source,
            "primary_family": "\u5f85\u5224\u65ad",
            "secondary_families": [],
            "score": 0,
            "why": "\u5ba2\u6237\u63cf\u8ff0\u4e2d\u8fd8\u6ca1\u6709\u8db3\u591f\u7684\u6750\u6599\u7528\u9014\u7ebf\u7d22\uff0c\u5148\u8ffd\u95ee\u5e94\u7528\u4f4d\u7f6e\u3001\u7ed3\u6784\u548c\u5de5\u827a\u6761\u4ef6\uff0c\u518d\u5224\u65ad\u662f\u8986\u76d6\u819c\u3001\u7eaf\u80f6\u3001\u8865\u5f3a\u8fd8\u662fFCCL\u3002",
            "questions": UNCLEAR_QUESTIONS,
            "risk_checks": problem_risks,
            "search_terms": ["\u6750\u6599\u7528\u9014", "\u5de5\u827a\u95ee\u9898", "\u5ba2\u6237\u5e94\u7528"],
            "learning_topics": ["FPC\u6750\u6599\u9009\u578b\u95ee\u8bca", "\u5de5\u827a\u95ee\u9898\u6392\u67e5"],
            "document_needs": ["TDS", "\u5de5\u827a\u6761\u4ef6", "\u5ba2\u6237\u53e0\u6784"],
            "matches": [],
        }

    family_priority = {"stiffener": 0, "coverlay": 1, "adhesive": 2, "fccl": 3}
    scored.sort(key=lambda item: (-item[0], family_priority.get(item[1], 99), item[1]))
    primary_score, primary_key, primary = scored[0]
    secondary = [family["name"] for _, key, family in scored[1:3] if key != primary_key]
    if primary_key == "stiffener" and "\u7eaf\u80f6 / Bonding Sheet" not in secondary:
        secondary.append("\u7eaf\u80f6 / Bonding Sheet")

    risk_checks = list(primary["risks"])
    for risk in problem_risks:
        if risk not in risk_checks:
            risk_checks.append(risk)

    return {
        "query": source,
        "primary_family": primary["name"],
        "secondary_families": secondary,
        "score": primary_score,
        "why": primary["why"],
        "questions": primary["questions"],
        "risk_checks": risk_checks,
        "search_terms": primary["terms"],
        "learning_topics": primary["topics"],
        "document_needs": primary["docs"],
        "matches": [{"family": family["name"], "score": score} for score, _, family in scored],
    }
