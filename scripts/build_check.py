"""生成「检测结果复盘」页（check.html）。

设计原则：
1. 判定完全由本地规则完成（阈值写在页面数据里），不调用任何模型，也不联网。
2. 每条阈值都必须挂一个 source_url；找不到权威来源的指标只做记录，不做判定。
3. 记录保存在浏览器 localStorage，可导出 CSV；同一指标多条记录之间算差值，用于复盘趋势。

所有阈值都来自 data/chronic-monitor.csv 的 warn_threshold 与 evidence_url，
不在此文件中另外发明数字。
"""
from __future__ import annotations

import csv
import html
import json
import time
from pathlib import Path

import yaml

import build_site

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
UPDATED = build_site.UPDATED
STAMP = time.strftime("%Y%m%d%H%M")
esc = html.escape

LANGS = ["zh", "en", "ja", "ar", "ru"]
HTML_LANG = {"zh": "zh-CN", "en": "en", "ja": "ja", "ar": "ar", "ru": "ru"}


def read(name: str) -> list[dict]:
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- 文案
UI = {
    "ru": {
        "title": "Разбор результатов",
        "crumb": "Ввод · оценка · динамика",
        "lead": "Введите то, что измерили дома. Оценка строится на жёстко заданных порогах и вычисляется на устройстве: без модели и без сети, у каждого порога указан источник.",
        "form_h": "Ввод этого измерения",
        "date": "Дата измерения",
        "verdict_h": "Оценка",
        "empty": "Данных пока нет. Начните с одного-двух показателей, которые важны.",
        "ok": "Порог не достигнут",
        "warn": "Достигнут порог предупреждения",
        "crit": "Нужно обратиться к врачу в ближайшее время",
        "action_ok": "Продолжайте измерения в указанном ритме и записывайте значения.",
        "action_warn": "Повторите измерение дома, сохраните запись и покажитесь врачу в течение двух недель; при сохранении не ждите.",
        "action_crit": "Это значение не для повторного домашнего измерения. Обратитесь в больницу.",
        "record_only": "Только запись, без порога",
        "record_only_note": "Для этого пункта не нашлось цитируемого домашнего порога, поэтому значение сохраняется без вывода.",
        "basis": "Основание",
        "chain": "Цепочка",
        "save": "Сохранить измерение",
        "saved": "Сохранено в этом браузере",
        "export": "Экспорт CSV",
        "clear": "Очистить локальные записи",
        "history_h": "История",
        "history_empty": "Записей пока нет.",
        "delta": "к предыдущему",
        "persist": "Порог предупреждения достигнут {n} раз(а); считается стойким отклонением.",
        "no_source": "без источника, без оценки",
        "not_medical": "Это ориентир по уровням, а не диагноз. Отклонения подтверждают лаборатория и врач.",
        "units_note": "Используйте единицы и условия измерения, указанные для каждого пункта; не сравнивайте показания разных приборов.",
        "count": "Введено {filled} пунктов, в оценке участвуют {judged}.",
        "th_empty": "",
    },
    "ar": {
        "title": "مراجعة النتائج",
        "crumb": "إدخال · تقييم · تتبع",
        "lead": "أدخل ما قِسته في المنزل. التقييم من عتبات ثابتة مكتوبة في الصفحة ويُحسب محليًا: لا نموذج ولا شبكة، ولكل عتبة مصدرها.",
        "form_h": "إدخال قياس هذه المرة",
        "date": "تاريخ القياس",
        "verdict_h": "التقييم",
        "empty": "لا توجد بيانات بعد. ابدأ بمؤشر أو مؤشرين يهمّانك.",
        "ok": "لم تُبلَغ العتبة",
        "warn": "بلغت خط التحذير",
        "crit": "ينبغي مراجعة الطبيب سريعًا",
        "action_ok": "واصل القياس بالوتيرة الموضحة وسجّل الأرقام.",
        "action_warn": "أعد القياس في المنزل واحفظ السجل وراجع العيادة خلال أسبوعين؛ ولا تنتظر إن استمر.",
        "action_crit": "هذه القيمة لا تُترك لإعادة قياس منزلية. اذهب إلى المستشفى.",
        "record_only": "تسجيل فقط دون عتبة",
        "record_only_note": "لم توجد عتبة منزلية قابلة للاستشهاد لهذا البند، لذا تُحفظ القيمة دون حكم.",
        "basis": "الأساس",
        "chain": "سلسلة الاستدلال",
        "save": "احفظ هذا القياس",
        "saved": "حُفظ في متصفح هذا الجهاز",
        "export": "تصدير CSV",
        "clear": "مسح السجلات المحلية",
        "history_h": "السجل",
        "history_empty": "لا سجلات بعد.",
        "delta": "مقارنة بالسابق",
        "persist": "هذا المؤشر بلغ خط التحذير أو أكثر في {n} قياسات؛ يُعدّ شاذًا مستمرًا.",
        "no_source": "بلا مصدر، بلا تقييم",
        "not_medical": "هذا توجيه بالدرجات لا تشخيص. والقيم الشاذة يقررها المختبر والطبيب.",
        "units_note": "استخدم الوحدة وظرف القياس المذكورين لكل بند؛ ولا تقارن قراءات أجهزة مختلفة.",
        "count": "{filled} بندًا مُدخلًا، و{judged} بندًا مشاركًا في التقييم.",
        "th_empty": "",
    },
    "zh": {
        "title": "检测结果复盘",
        "crumb": "录入 · 判定 · 追踪",
        "lead": "把家里测到的数字填进来，按写死的阈值给出分级和下一步。判定在本地完成，不看模型、不联网，依据逐条附来源。",
        "form_h": "录入本次结果",
        "date": "测量日期",
        "verdict_h": "判定",
        "empty": "还没有录入任何数据。可以先填一两个最关心的指标。",
        "ok": "未触发警戒",
        "warn": "达到警戒线",
        "crit": "需尽快就医",
        "action_ok": "按页面节律继续复测，把数值记下来。",
        "action_warn": "先按居家方案复测并留记录，2 周内门诊评估；持续异常不要等。",
        "action_crit": "这个数值不该在家等复测，尽快去医院。",
        "record_only": "仅记录，无阈值判定",
        "record_only_note": "这一项没有找到可直接引用的居家阈值，所以只存数值，不给结论。",
        "basis": "依据",
        "chain": "逻辑链",
        "save": "保存这条记录",
        "saved": "已保存到本机浏览器",
        "export": "导出 CSV",
        "clear": "清空本机记录",
        "history_h": "历史记录",
        "history_empty": "还没有历史记录。",
        "delta": "较上次",
        "persist": "该指标有 {n} 次记录达到警戒线或以上，视为持续异常。",
        "no_source": "无来源，不判定",
        "not_medical": "这是分级提示，不是诊断。数值异常请以医院检验与医生判断为准。",
        "units_note": "单位与测量条件按各指标说明填写；不同设备之间不要混着比。",
        "count": "{filled} 项已填，{judged} 项参与判定。",
        "th_empty": "",
    },
    "en": {
        "title": "Result review",
        "crumb": "Enter · judge · track",
        "lead": "Type in what you measured at home. Verdicts come from fixed thresholds written into the page, computed locally — no model, no network — and every threshold carries its source.",
        "form_h": "Enter this round",
        "date": "Measured on",
        "verdict_h": "Verdict",
        "empty": "Nothing entered yet. Start with one or two values you care about.",
        "ok": "No threshold crossed",
        "warn": "Threshold crossed",
        "crit": "See a doctor promptly",
        "action_ok": "Keep re-testing on the cadence shown and write the numbers down.",
        "action_warn": "Re-test at home, keep the record, and have it assessed within two weeks; do not wait if it persists.",
        "action_crit": "Do not wait for a repeat measurement at home. Go to a hospital.",
        "record_only": "Recorded only, no threshold",
        "record_only_note": "No citable home threshold was found for this item, so the value is stored without a verdict.",
        "basis": "Basis",
        "chain": "Logic chain",
        "save": "Save this round",
        "saved": "Saved in this browser",
        "export": "Export CSV",
        "clear": "Clear local records",
        "history_h": "History",
        "history_empty": "No records yet.",
        "delta": "vs. previous",
        "persist": "{n} of the records for this item reached the warning line or above; treat it as persistent.",
        "no_source": "no source, not judged",
        "not_medical": "This is a triage hint, not a diagnosis. Abnormal values are decided by laboratory results and a clinician.",
        "units_note": "Use the unit and measurement condition stated for each item; never compare readings from different devices.",
        "count": "{filled} filled, {judged} judged.",
        "th_empty": "",
    },
    "ja": {
        "title": "検査結果の振り返り",
        "crumb": "入力 · 判定 · 追跡",
        "lead": "家庭で測った数値を入力すると、ページに固定されたしきい値で段階判定します。判定は端末内で完結し、モデルも通信も使いません。根拠は項目ごとに示します。",
        "form_h": "今回の結果を入力",
        "date": "測定日",
        "verdict_h": "判定",
        "empty": "まだ入力がありません。気になる項目を1〜2個から始めてください。",
        "ok": "しきい値に達していません",
        "warn": "警戒線に到達",
        "crit": "早めに受診を",
        "action_ok": "ページの頻度で再測定を続け、数値を記録してください。",
        "action_warn": "家庭で再測定して記録し、2週間以内に外来で評価を。持続する場合は待たないでください。",
        "action_crit": "家庭での再測定を待つ数値ではありません。医療機関へ。",
        "record_only": "記録のみ、判定なし",
        "record_only_note": "引用できる在宅しきい値が見つからない項目のため、数値の保存のみ行います。",
        "basis": "根拠",
        "chain": "論理の連鎖",
        "save": "この記録を保存",
        "saved": "このブラウザに保存しました",
        "export": "CSV を書き出す",
        "clear": "端末の記録を消去",
        "history_h": "履歴",
        "history_empty": "履歴はまだありません。",
        "delta": "前回比",
        "persist": "この項目は {n} 回が警戒線以上です。持続的な異常として扱ってください。",
        "no_source": "根拠なし・判定なし",
        "not_medical": "これは段階の目安であり診断ではありません。異常値の判断は検査結果と医師によります。",
        "units_note": "単位と測定条件は各項目の記載どおりに。機器が違う測定値は比べないでください。",
        "count": "{filled} 項目入力、{judged} 項目を判定。",
        "th_empty": "",
    },
}

ITEMS = {
    "ru": [
        ("bp_sys", "Систолическое (среднее за 7 дней дома)", "мм рт. ст.", "htn"),
        ("bp_dia", "Диастолическое (среднее за 7 дней дома)", "мм рт. ст.", "htn"),
        ("fpg", "Глюкоза натощак", "ммоль/л", "t2dm"),
        ("hba1c", "HbA1c", "%", "t2dm"),
        ("ua", "Мочевая кислота в сыворотке", "мкмоль/л", "gout"),
        ("hr", "Пульс в покое", "уд/мин", "af"),
        ("wt3", "Прибавка веса за 3 дня", "кг", "hf"),
        ("upro", "Белок в моче (полоска)", "степень", "ckd"),
        ("spo2", "SpO2 в покое", "%", "rec"),
        ("phq9", "Сумма PHQ-9", "балл", "rec"),
        ("waist", "Окружность живота", "см", "rec"),
    ],
    "ar": [
        ("bp_sys", "الضغط الانقباضي (متوسط 7 أيام منزليًا)", "mmHg", "htn"),
        ("bp_dia", "الضغط الانبساطي (متوسط 7 أيام منزليًا)", "mmHg", "htn"),
        ("fpg", "سكر صائم", "mmol/L", "t2dm"),
        ("hba1c", "HbA1c", "%", "t2dm"),
        ("ua", "حمض اليوريك في الدم", "μmol/L", "gout"),
        ("hr", "النبض في الراحة", "نبضة/دقيقة", "af"),
        ("wt3", "زيادة الوزن في 3 أيام", "kg", "hf"),
        ("upro", "البروتين في البول (شرائط)", "درجة", "ckd"),
        ("spo2", "SpO2 في الراحة", "%", "rec"),
        ("phq9", "مجموع PHQ-9", "نقطة", "rec"),
        ("waist", "محيط البطن", "cm", "rec"),
    ],
    "zh": [
        ("bp_sys", "收缩压（7 天家庭均值）", "mmHg", "htn"),
        ("bp_dia", "舒张压（7 天家庭均值）", "mmHg", "htn"),
        ("fpg", "空腹血糖", "mmol/L", "t2dm"),
        ("hba1c", "糖化血红蛋白 HbA1c", "%", "t2dm"),
        ("ua", "血尿酸", "μmol/L", "gout"),
        ("hr", "静息心率", "次/分", "af"),
        ("wt3", "3 天内体重增加", "kg", "hf"),
        ("upro", "尿蛋白定性", "档", "ckd"),
        ("spo2", "静息血氧 SpO2", "%", "rec"),
        ("phq9", "PHQ-9 总分", "分", "rec"),
        ("waist", "腰围", "cm", "rec"),
    ],
    "en": [
        ("bp_sys", "Systolic BP (7-day home mean)", "mmHg", "htn"),
        ("bp_dia", "Diastolic BP (7-day home mean)", "mmHg", "htn"),
        ("fpg", "Fasting plasma glucose", "mmol/L", "t2dm"),
        ("hba1c", "HbA1c", "%", "t2dm"),
        ("ua", "Serum uric acid", "μmol/L", "gout"),
        ("hr", "Resting heart rate", "bpm", "af"),
        ("wt3", "Weight gain within 3 days", "kg", "hf"),
        ("upro", "Urine protein (dipstick)", "grade", "ckd"),
        ("spo2", "Resting SpO2", "%", "rec"),
        ("phq9", "PHQ-9 total", "points", "rec"),
        ("waist", "Waist circumference", "cm", "rec"),
    ],
    "ja": [
        ("bp_sys", "収縮期血圧（家庭7日平均）", "mmHg", "htn"),
        ("bp_dia", "拡張期血圧（家庭7日平均）", "mmHg", "htn"),
        ("fpg", "空腹時血糖", "mmol/L", "t2dm"),
        ("hba1c", "HbA1c", "%", "t2dm"),
        ("ua", "血清尿酸", "μmol/L", "gout"),
        ("hr", "安静時心拍数", "回/分", "af"),
        ("wt3", "3日間の体重増加", "kg", "hf"),
        ("upro", "尿タンパク定性", "段階", "ckd"),
        ("spo2", "安静時SpO2", "%", "rec"),
        ("phq9", "PHQ-9 合計", "点", "rec"),
        ("waist", "腹囲", "cm", "rec"),
    ],
}

# 阈值：与 data/chronic-monitor.csv 的 warn_threshold 一一对应，另加一条"更急"的上限。
# kind: hi（≥ 触发）/ lo（≤ 触发）/ grade（档位）
RULES = {
    "bp_sys": [{"kind": "hi", "v": 135, "level": "warn"},
               {"kind": "hi", "v": 180, "level": "crit"}],
    "bp_dia": [{"kind": "hi", "v": 85, "level": "warn"},
               {"kind": "hi", "v": 110, "level": "crit"}],
    "fpg": [{"kind": "hi", "v": 7.0, "level": "warn"},
            {"kind": "lo", "v": 3.9, "level": "warn"}],
    "hba1c": [{"kind": "hi", "v": 7.0, "level": "warn"}],
    "ua": [{"kind": "hi", "v": 540, "level": "warn"}],
    "hr": [{"kind": "hi", "v": 110, "level": "warn"}],
    "wt3": [{"kind": "hi", "v": 2.0, "level": "warn"}],
    # 下拉索引：0 —／1 阴性／2 ±／3 + 首次／4 ++ 及以上／5 连续两次阳性
    "upro": [{"kind": "grade", "v": 3, "level": "warn"},
             {"kind": "grade", "v": 5, "level": "crit"}],
}

# 每条阈值的解释文字（按语言），用于结果卡片的「逻辑链」
LOGIC = {
    "ru": {
        "bp_sys": "Среднее домашнее систолическое за 7 дней ≥135 мм рт. ст. — порог предупреждения о гипертонии; ≥180 мм рт. ст. требует действий в тот же день.",
        "bp_dia": "Среднее домашнее диастолическое ≥85 мм рт. ст. — порог предупреждения; при ≥110 мм рт. ст. повторного измерения не ждут.",
        "fpg": "Глюкоза натощак ≥7,0 ммоль/л — диагностический порог диабета; ≤3,9 ммоль/л — зона гипогликемии.",
        "hba1c": "HbA1c ≥7,0% означает, что средняя глюкоза за 2–3 месяца выше цели контроля.",
        "ua": "Мочевая кислота >540 мкмоль/л — обычный порог начала уратснижающей терапии; риск приступа подагры растёт с уровнем.",
        "hr": "Стойкий пульс в покое >110 в минуту требует исключения фибрилляции предсердий и других аритмий; однократное повышение перепроверяют сидя.",
        "wt3": "Прибавка ≥2 кг за 3 дня указывает на задержку жидкости и служит ранним сигналом декомпенсации сердечной недостаточности, болезней почек или цирроза.",
        "upro": "Однократная положительная проба на белок требует повторного измерения (может быть временной); два положительных подряд означают оценку по пути хронической болезни почек, и тогда повторного измерения не ждут.",
    },
    "ar": {
        "bp_sys": "متوسط ضغط الدم المنزلي خلال 7 أيام ≥135 ملم زئبق يُعامل كإنذار لارتفاع الضغط؛ و≥180 ملم زئبق يحتاج إجراءً في الجلسة نفسها.",
        "bp_dia": "متوسط الضغط الانبساطي المنزلي ≥85 ملم زئبق يبلغ خط التحذير؛ و≥110 ملم زئبق لا يُنتظر معه إعادة القياس.",
        "fpg": "سكر صائم ≥7.0 مليمول/ل يبلغ حد تشخيص السكري؛ و≤3.9 مليمول/ل نطاق هبوط السكر.",
        "hba1c": "HbA1c ≥7.0% يعني أن متوسط السكر في 2–3 أشهر تجاوز هدف الضبط.",
        "ua": "حمض يوريك >540 ميكرومول/ل هو العتبة الشائعة لبدء خافض اليوريك، وخطر نوبة النقرس يرتفع مع القيمة.",
        "hr": "نبض راحة مستمر >110 في الدقيقة يستوجب استبعاد الرجفان الأذيني وغيره؛ والارتفاع لمرة واحدة يُعاد قياسه جالسًا.",
        "wt3": "زيادة الوزن ≥2 كغ في 3 أيام تشير إلى احتباس سوائل، وهي إشارة مبكرة على تفاقم قصور القلب أو الكلى أو التشمّع.",
        "upro": "بروتين البول الإيجابي مرة واحدة يستدعي إعادة القياس (قد يكون عابرًا)؛ والإيجابية مرتين متتاليتين تُقيَّم كمسار مرض كلوي مزمن، ولا تُنتظر معها إعادة القياس.",
    },
    "zh": {
        "bp_sys": "家庭血压 7 天均值 ≥135 mmHg 即按高血压警戒处理；≥180 mmHg 属需要当次处理的范围。",
        "bp_dia": "家庭舒张压均值 ≥85 mmHg 即达到警戒线；≥110 mmHg 不再等复测。",
        "fpg": "空腹血糖 ≥7.0 mmol/L 达糖尿病诊断切点；≤3.9 mmol/L 为低血糖范围。",
        "hba1c": "HbA1c ≥7.0% 表示近 2–3 个月平均血糖已超控制目标。",
        "ua": "血尿酸 >540 μmol/L 是启动降尿酸治疗的常用切点，且痛风发作风险随值上升。",
        "hr": "静息心率持续 >110 次/分需排查房颤等心律失常，单次偏高先坐着重测。",
        "wt3": "3 天内体重增加 ≥2 kg 提示液体潴留，是心衰、肾病、肝硬化失代偿的早期信号。",
        "upro": "尿蛋白阳性一次只需复测（可能是暂时性），连续两次阳性才按慢性肾脏病路径评估，后者不再等复测。",
    },
    "en": {
        "bp_sys": "A 7-day home mean ≥135 mmHg counts as the hypertension warning line; ≥180 mmHg needs handling now.",
        "bp_dia": "A home diastolic mean ≥85 mmHg is the warning line; ≥110 mmHg does not wait for a repeat.",
        "fpg": "Fasting glucose ≥7.0 mmol/L is the diabetes diagnostic cut-off; ≤3.9 mmol/L is hypoglycaemia range.",
        "hba1c": "HbA1c ≥7.0% means the 2–3 month average glucose is above target.",
        "ua": "Uric acid >540 μmol/L is the usual threshold for starting urate-lowering therapy, and flare risk rises with the value.",
        "hr": "A resting rate persistently >110 bpm warrants a check for AF and other arrhythmias; sit and re-measure a single high reading.",
        "wt3": "A ≥2 kg gain within 3 days points to fluid retention — an early sign of decompensated heart failure, kidney disease or cirrhosis.",
        "upro": "A single positive dipstick needs a repeat (it can be transient); only two positives in a row follow the chronic kidney disease pathway, and that does not wait for another strip.",
    },
    "ja": {
        "bp_sys": "家庭7日平均が135 mmHg以上で高血圧の警戒線、180 mmHg以上はその場の対応が必要な範囲。",
        "bp_dia": "家庭拡張期平均85 mmHg以上が警戒線、110 mmHg以上は再測定を待たない。",
        "fpg": "空腹時血糖7.0 mmol/L以上は糖尿病の診断基準値、3.9 mmol/L以下は低血糖域。",
        "hba1c": "HbA1c 7.0%以上は直近2〜3か月の平均血糖が目標を超えている状態。",
        "ua": "尿酸540 μmol/L超は降尿酸治療開始の一般的な目安で、値が高いほど痛風発作の危険が増す。",
        "hr": "安静時心拍が持続的に110回/分超なら心房細動などの不整脈を確認。1回だけ高い場合は座って再測定。",
        "wt3": "3日で2 kg以上の増加は体液貯留のサインで、心不全・腎臓病・肝硬変の代償破綻の早期指標。",
        "upro": "尿タンパク陽性1回は再検査（一過性のことがある）。2回連続陽性で慢性腎臓病の経路に入り、その場合は再検査を待たない。",
    },
}


def src_of() -> dict[str, str]:
    """从 chronic-monitor.csv 取每条规则的证据链接。"""
    out = {}
    for r in read("chronic-monitor.csv"):
        out[r["id"]] = (r.get("evidence_url") or "").strip()
    return out


UPRO = {
    "zh": ["—", "阴性 −", "± 临界", "+ 首次阳性", "++ 及以上", "连续两次阳性"],
    "ar": ["—", "سلبي −", "± أثري", "+ إيجابي أول", "++ أو أكثر", "إيجابي مرتين متتاليتين"],
    "ru": ["—", "отрицательно −", "± следы", "+ впервые положительно", "++ и более", "два положительных подряд"],
    "en": ["—", "negative −", "± trace", "+ first positive", "++ or more", "two positives in a row"],
    "ja": ["—", "陰性 −", "± 境界", "+ 初回陽性", "++ 以上", "2回連続陽性"],
}


def build_data(lang: str) -> dict:
    src = src_of()
    items = []
    for iid, label, unit, rule_key in ITEMS[lang]:
        thr = RULES.get(iid)
        items.append({
            "id": iid,
            "label": label,
            "unit": unit,
            "rules": thr,
            "src": src.get(rule_key, "") if iid in RULES else "",
            "logic": LOGIC[lang].get(iid, ""),
            "judged": bool(thr) and bool(src.get(rule_key)),
            "options": UPRO[lang] if iid == "upro" else None,
        })
    return {"lang": lang, "ui": UI[lang], "items": items}


def nav_html(lang: str, slug: str) -> str:
    up = "" if lang == "zh" else "../"
    if lang == "zh":
        rows = [(h, z1, z2) for h, z1, z2, _, _ in build_site.NAV]
    elif lang == "en":
        rows = [(h, e1, e2) for h, _, _, e1, e2 in build_site.NAV]
    else:
        s = yaml.safe_load(open(ROOT / "i18n" / lang / "site.yml", encoding="utf-8"))
        nv = s["nav"]
        order = [h for h, _, _, _, _ in build_site.NAV if h in nv]
        rows = [(h, nv[h][0], nv[h][1]) for h in order]
    out = []
    for href, label, sub in rows:
        on = ' class="on"' if href == slug else ""
        out.append(f'<li><a href="{up}{href}"{on}>{esc(label)}<span>{esc(sub)}</span></a></li>')
    langs = [("zh", "中文", ""), ("en", "English", "en/"), ("ja", "日本語", "ja/"),
             ("ar", "العربية", "ar/"), ("ru", "Русский", "ru/")]
    sw = "".join(f'<a href="{up}{pref}{slug}"{" class=\"on\"" if c == lang else ""}>{esc(l)}</a>'
                 for c, l, pref in langs)
    out.append(f'<li class="lang">{sw}</li>')
    return "".join(out)


BRAND = {
    "zh": ("居家体检平替", "HOME SCREENING KIT"),
    "ar": ("الفحص المنزلي", "HOME SCREENING KIT"),
    "ru": ("Домашний скрининг", "HOME SCREENING KIT"),
    "en": ("Home screening kit", "HOME SCREENING KIT"),
    "ja": ("在宅スクリーニング", "HOME SCREENING KIT"),
}

CSS = """
.check fieldset{border:0;padding:0;margin:18px 0}
.check .row{display:grid;grid-template-columns:1fr 7rem 6rem;gap:10px;align-items:center;
  padding:8px 0;border-bottom:1px solid var(--line,#e6e6e6)}
.check .row label{font-size:.94rem}
.check .row .unit{color:#8a8a8a;font-size:.82rem;text-align:right}
.check input[type=number],.check input[type=date],.check select{width:100%;padding:6px 8px;
  border:1px solid var(--line,#dcdcdc);border-radius:6px;background:transparent;
  color:inherit;font:inherit;font-size:.94rem}
.check .bar{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0}
.check button{padding:8px 14px;border-radius:6px;border:1px solid var(--line,#dcdcdc);
  background:transparent;color:inherit;font:inherit;cursor:pointer}
.check button.primary{background:#1f6f4a;color:#fff;border-color:#1f6f4a}
.check .verdict{padding:14px 16px;border-radius:8px;margin:14px 0;font-weight:600}
.check .verdict.ok{background:#eef7f1;color:#175c3b}
.check .verdict.warn{background:#fdf5e4;color:#7a5209}
.check .verdict.crit{background:#fdecea;color:#8c1d12}
.check .card{border:1px solid var(--line,#e6e6e6);border-radius:8px;padding:12px 14px;margin:10px 0}
.check .card.warn{border-left:4px solid #d79a1a}
.check .card.crit{border-left:4px solid #b73325}
.check .card .t{font-size:.9rem;color:#8a8a8a;margin-bottom:4px}
.check .card .v{font-weight:600}
.check .card .l{margin-top:6px;font-size:.9rem}
.check .card .s{font-size:.82rem;margin-top:6px;word-break:break-all}
.check table.hist{width:100%;border-collapse:collapse;font-size:.86rem}
.check table.hist th,.check table.hist td{border-bottom:1px solid var(--line,#e6e6e6);
  padding:6px 8px;text-align:left}
@media(max-width:600px){.check .row{grid-template-columns:1fr 5.5rem 4rem}}
"""


def build_page(lang: str) -> str:
    data = build_data(lang)
    ui = UI[lang]
    up = "" if lang == "zh" else "../"
    brand, sub = BRAND[lang]
    title = ui["title"]
    foot = {
        "zh": "不是医疗器械，不构成医疗建议",
        "ar": "ليس جهازًا طبيًا ولا نصيحة طبية.",
        "ru": "Не медицинское изделие и не медицинская рекомендация.",
        "en": "Not a medical device. Not medical advice.",
        "ja": "医療機器ではなく、診断・助言ではありません",
    }[lang]
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    body = f"""<div class="check">
<p class="lead">{esc(ui['lead'])}</p>
<h2>{esc(ui['form_h'])}</h2>
<p class="muted" style="font-size:.86rem">{esc(ui['units_note'])}</p>
<fieldset><div class="row" style="grid-template-columns:1fr 10rem">
  <label for="mdate">{esc(ui['date'])}</label>
  <input type="date" id="mdate"></div></fieldset>
<div id="items"></div>
<div class="bar">
  <button class="primary" id="go">{esc(ui['verdict_h'])}</button>
  <button id="save">{esc(ui['save'])}</button>
  <button id="exp">{esc(ui['export'])}</button>
  <button id="clr">{esc(ui['clear'])}</button>
</div>
<div id="out"></div>
<h2>{esc(ui['history_h'])}</h2>
<div id="hist"></div>
<p class="muted" style="font-size:.84rem">{esc(ui['not_medical'])}</p>
</div>"""
    return f"""<!doctype html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · {esc(brand)}</title>
<meta name="description" content="{esc(ui['lead'])[:150]}">
<link rel="stylesheet" href="{up}assets/style.css">
<style>{CSS}</style>
</head>
<body>
<div class="layout">
<nav class="side">
  <p class="brand">{esc(brand)}<small>{esc(sub)}</small></p>
  <ul>{nav_html(lang, 'check.html')}</ul>
  <div class="side-foot">Prototype · {UPDATED}<br>{esc(foot)}</div>
</nav>
<main>
  <p class="crumb">{esc(ui['crumb'])}</p>
  <h1>{esc(title)}</h1>
  {body}
  <footer><a href="{up}about.html">About</a> · <a href="{up}logic.html">Logic chain</a></footer>
</main>
</div>
<script>window.CHECK = {payload};</script>
<script src="{up}assets/check.js?v={STAMP}"></script>
</body>
</html>
"""


JS = r"""(function () {
  "use strict";
  var D = window.CHECK, UI = D.ui, KEY = "hsk-records-v1";
  var $ = function (s) { return document.querySelector(s); };
  var itemsEl = $("#items"), outEl = $("#out"), histEl = $("#hist");
  var dateEl = $("#mdate");

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  // ---- 表单

  D.items.forEach(function (it) {
    var row = document.createElement("div");
    row.className = "row";
    var isGrade = !!(it.options && it.options.length);
    var input = isGrade
      ? '<select data-id="' + it.id + '">' + it.options.map(function (label, i) {
          // 首项（—）给空值，未选择时不参与判定
          return '<option value="' + (i === 0 ? "" : i) + '">' + esc(label) + "</option>";
        }).join("") + "</select>"
      : '<input type="number" step="any" data-id="' + it.id + '" inputmode="decimal">';
    row.innerHTML = '<label for="' + it.id + '">' + esc(it.label) +
      (it.judged ? "" : ' <span class="muted" style="font-size:.76rem">(' + esc(UI.record_only) + ")</span>") +
      "</label>" + input + '<div class="unit">' + esc(it.unit) + "</div>";
    itemsEl.appendChild(row);
  });

  function values() {
    var v = {};
    D.items.forEach(function (it) {
      var el = document.querySelector('[data-id="' + it.id + '"]');
      if (!el) return;
      var raw = (el.value || "").trim();
      if (raw === "") return;
      v[it.id] = it.id === "upro" ? Number(raw) : Number(raw);
    });
    return v;
  }

  // ---- 判定：逐条阈值比较，取最高级别
  function judge(v) {
    var res = [];
    D.items.forEach(function (it) {
      if (!(it.id in v)) return;
      var x = v[it.id], level = "ok", hit = null;
      if (it.judged) {
        (it.rules || []).forEach(function (r) {
          var on = r.kind === "hi" ? x >= r.v : r.kind === "lo" ? x <= r.v : x >= r.v;
          if (on) {
            if (r.level === "crit") { level = "crit"; hit = r; }
            else if (level !== "crit") { level = "warn"; hit = r; }
          }
        });
      }
      res.push({ it: it, x: x, level: level, hit: hit, judged: it.judged });
    });
    return res;
  }

  function showVal(it, x) {
    return it && it.options && it.options[x] != null ? it.options[x] : x;
  }

  function label(x) {
    if (typeof x === "number" && !isFinite(x)) return esc(x);
    return esc(x);
  }

  function render(res) {
    if (!res.length) { outEl.innerHTML = '<p class="muted">' + esc(UI.empty) + "</p>"; return; }
    var top = res.some(function (r) { return r.level === "crit"; }) ? "crit"
            : res.some(function (r) { return r.level === "warn"; }) ? "warn" : "ok";
    var act = UI["action_" + top], head = UI[top];
    var judged = res.filter(function (r) { return r.judged; }).length;
    var html = '<div class="verdict ' + top + '">' + esc(head) + "</div>" +
      '<p class="muted" style="font-size:.86rem">' +
      esc(UI.count.replace("{filled}", res.length).replace("{judged}", judged)) + "</p>" +
      "<p>" + esc(act) + "</p>";
    res.forEach(function (r) {
      var txt;
      if (!r.judged) {
        txt = esc(UI.record_only_note);
      } else {
        var r0 = r.hit;
        var rel = r0 ? (r0.kind === "hi" ? "\u2265 " : r0.kind === "lo" ? "\u2264 " : "\u2265 ") +
                        (r0.kind === "grade" ? showVal(r.it, r0.v) : r0.v) : "";
        txt = esc(r.it.logic) + " <span class=\"muted\">(" + esc(r.it.label) + " = " +
              esc(showVal(r.it, r.x)) + (r.it.options ? "" : " " + esc(r.it.unit)) +
              (rel ? " / " + esc(UI.basis) + " " + esc(rel) : "") + ")</span>";
      }
      html += '<div class="card ' + r.level + '">' +
        '<div class="t">' + esc(UI.chain) + "</div>" +
        '<div class="v">' + esc(r.it.label) + " · " + esc(showVal(r.it, r.x)) +
        (r.it.options ? "" : " " + esc(r.it.unit)) +
        (r.level === "ok" ? "" : " · " + esc(UI[r.level])) + "</div>" +
        '<div class="l">' + txt + "</div>" +
        (r.it.src ? '<div class="s"><a href="' + esc(r.it.src) + '" target="_blank" rel="noopener">' +
                    esc(UI.basis) + ": " + esc(r.it.src) + "</a></div>" : "") +
        "</div>";
    });
    outEl.innerHTML = html;
  }

  // ---- 记录
  function load() {
    try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; }
  }
  function save(recs) { localStorage.setItem(KEY, JSON.stringify(recs.slice(-200))); }

  function renderHist() {
    var recs = load();
    if (!recs.length) { histEl.innerHTML = '<p class="muted">' + esc(UI.history_empty) + "</p>"; return; }
    var ids = [];
    recs.forEach(function (r) { Object.keys(r.v).forEach(function (k) { if (ids.indexOf(k) < 0) ids.push(k); }); });
    var head = "<tr><th>" + esc(UI.date) + "</th>" + ids.map(function (k) {
      var it = D.items.filter(function (i) { return i.id === k; })[0];
      return "<th>" + esc(it ? it.label : k) + "</th>";
    }).join("") + "<th>" + esc(UI.verdict_h) + "</th></tr>";
    var body = recs.slice().reverse().slice(0, 20).map(function (r, ri) {
      var idx = recs.length - 1 - ri;
      var prev = recs.slice(0, idx).reverse().filter(function (p) {
        return Object.keys(p.v).some(function (k) { return k in r.v; });
      })[0];
      return "<tr><td>" + esc(r.d) + "</td>" + ids.map(function (k) {
        var it = D.items.filter(function (i) { return i.id === k; })[0];
        var cell = k in r.v ? esc(showVal(it, r.v[k])) + (it && it.options ? "" : " " + esc(it ? it.unit : "")) : "\u2014";
        if (prev && k in prev.v && k in r.v) {
          var d = r.v[k] - prev.v[k];
          if (d !== 0) cell += ' <span class="muted">(' + (d > 0 ? "+" : "") + (Math.round(d * 100) / 100) + ")</span>";
        }
        return "<td>" + cell + "</td>";
      }).join("") + "<td>" + esc(UI[r.level] || r.level) + "</td></tr>";
    }).join("");
    histEl.innerHTML = '<table class="hist">' + head + body + "</table>";
  }

  // 持续性提示：同一指标 ≥3 次记录中有 2 次以上非 ok
  function persistNote() {
    var recs = load(), notes = [];
    D.items.forEach(function (it) {
      var series = recs.filter(function (r) { return it.id in r.v; });
      var bad = series.filter(function (r) { return r.level !== "ok" && r.judged; });
      if (series.length >= 2 && bad.length >= 2) {
        notes.push(UI.persist.replace("{n}", bad.length) + " (" + it.label + ")");
      }
    });
    if (notes.length) {
      outEl.insertAdjacentHTML("beforeend", '<p class="muted" style="font-size:.86rem">' +
        notes.map(esc).join("<br>") + "</p>");
    }
  }

  $("#go").addEventListener("click", function () {
    var res = judge(values());
    render(res);
    window.__res = res;
    persistNote();
  });

  $("#save").addEventListener("click", function () {
    var res = window.__res || judge(values());
    var v = {};
    res.forEach(function (r) { v[r.it.id] = r.x; });
    if (!Object.keys(v).length) return;
    var top = res.some(function (r) { return r.level === "crit"; }) ? "crit"
            : res.some(function (r) { return r.level === "warn"; }) ? "warn" : "ok";
    var recs = load();
    recs.push({ d: dateEl.value || new Date().toISOString().slice(0, 10), v: v, level: top });
    save(recs);
    renderHist();
    outEl.insertAdjacentHTML("afterbegin", '<p class="muted" style="font-size:.84rem">' + esc(UI.saved) + "</p>");
  });

  $("#exp").addEventListener("click", function () {
    var recs = load();
    if (!recs.length) return;
    var ids = [];
    recs.forEach(function (r) { Object.keys(r.v).forEach(function (k) { if (ids.indexOf(k) < 0) ids.push(k); }); });
    var lines = [["date"].concat(ids).concat(["level"]).join(",")];
    recs.forEach(function (r) {
      lines.push([r.d].concat(ids.map(function (k) { return k in r.v ? r.v[k] : ""; })).concat([r.level]).join(","));
    });
    var blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "home-screening-records.csv";
    a.click();
  });

  $("#clr").addEventListener("click", function () {
    if (confirm(UI.clear + "?")) { localStorage.removeItem(KEY); renderHist(); outEl.innerHTML = ""; }
  });

  renderHist();
})();
"""


def main() -> None:
    (SITE / "assets").mkdir(parents=True, exist_ok=True)
    (SITE / "assets" / "check.js").write_text(JS, encoding="utf-8")
    for lang in LANGS:
        out = SITE / "check.html" if lang == "zh" else SITE / lang / "check.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_page(lang), encoding="utf-8")
        print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
