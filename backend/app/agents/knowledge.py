"""Small cited knowledge base for the portfolio demo's retrieval step."""
from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeHit:
    content: str
    source: str


class KnowledgeBase:
    _documents = (
        ("售后服务规则 v1.0", "商品签收后 7 天内，包装和配件完整时可申请退货；质量问题需提交材料后人工复核。", ("退", "换", "售后", "退款")),
        ("智能门锁 Pro 产品说明 v1.0", "智能门锁 Pro 支持指纹、密码和临时访客密码，适用于标准入户门。", ("门锁", "功能", "安装", "参数")),
    )

    def search(self, query: str) -> list[KnowledgeHit]:
        return [KnowledgeHit(content, source) for source, content, keywords in self._documents if any(key in query for key in keywords)]
