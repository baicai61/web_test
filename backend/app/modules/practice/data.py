"""软件测试刷题 MVP 题库（365 题框架）。"""

from app.modules.practice.assembler import build_questions, framework_summary
from app.modules.practice.catalog import MVP_TOTAL, PRACTICE_CATEGORIES

QUESTIONS = build_questions()
PRACTICE_FRAMEWORK = framework_summary(QUESTIONS)
