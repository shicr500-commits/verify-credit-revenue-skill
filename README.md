# 授信收入真实性核查助手

> Credit Revenue Authenticity Verification Skill

面向商业银行客户经理、授信审查人员和风险管理人员的开源 Agent Skill。围绕授信客户营业收入的真实性、完整性、商业实质、履约交付和回款独立性，按照 AFP 严格步进机制执行财务异常扫描、交易抽样、“五流一能力”核查、资金穿透、证据评价、收入还原和授信处置分析。

当前版本：`v1.0.0`

## 核心能力

- S0—S12授信收入核查流程与用户确认机制；
- 合同流、发票流、资金流、交付流、业务信息流和经营能力核查；
- 虚构交易、资金闭环、循环贸易、关联交易、提前确认等异常路径识别；
- RRS风险分、ECS证据完整度和MRS授信重要性评价；
- 银行流水穿透、现场调查和交易对手访谈；
- 异常收入调整、第一还款来源分析及授信措施建议；
- Excel核查底稿和Word专项报告模板。

## 重要边界

本项目用于核查组织、调查辅助和风险提示，不代替银行授信审批、会计审计、监管认定或司法判断。财务异常、第三方回款、客户集中、现金流背离等信号不能单独证明收入造假。使用者必须区分事实、推断和建议，并确保结论强度不超过证据强度。

本公开版不隶属于、代表或披露任何特定银行的内部政策。请勿向公共模型、公开仓库或不受控服务上传真实客户身份信息、账号、流水、合同、商业秘密或内部风控参数。

## 仓库结构

```text
.
├── .agents/skills/verify-credit-revenue/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── references/
│   ├── scripts/
│   └── assets/
├── examples/
├── tools/
├── .github/workflows/
├── SECURITY.md
└── LICENSE
```

`SKILL.md`是运行入口；`references/`按需提供专业知识；`scripts/`提供确定性评分；`assets/`包含Excel与Word模板。共享或安装时必须保留完整技能目录，不能只复制`SKILL.md`。

## 安装与使用

### Codex或支持`.agents/skills`的Agent

将本仓库克隆到目标项目根目录，或把以下目录复制到现有项目：

```text
.agents/skills/verify-credit-revenue/
```

显式调用示例：

```text
$verify-credit-revenue 对这家制造业授信客户开展收入真实性快速诊断。
```

### WorkBuddy桌面端

在技能管理界面选择“导入技能文件夹”或“从仓库导入”，指向：

```text
.agents/skills/verify-credit-revenue/
```

不同版本的菜单名称可能略有差异。导入后优先用虚拟案例测试，不要直接上传真实授信资料。

### CodeBuddy Code

把技能目录复制到：

```text
.codebuddy/skills/verify-credit-revenue/
```

然后使用：

```text
/verify-credit-revenue 对该客户开展收入真实性核查。
```

### 其他Agent Skills兼容平台

选择包含`SKILL.md`的`verify-credit-revenue`完整文件夹导入。`agents/openai.yaml`属于OpenAI界面元数据；其他平台无法识别时可以忽略，但不影响核心工作流。

## 快速体验

将[虚拟案例](examples/anonymized-case.md)中的“建议测试指令”提交给已安装的Skill。系统应从S0开始识别核查目的和材料状态，而不是直接把异常认定为造假。

评分脚本示例：

```bash
python3 .agents/skills/verify-credit-revenue/scripts/calculate_revenue_risk.py \
  examples/scoring-input.example.json --pretty
```

RRS和ECS只用于核查优先级及证据充分性评价，不自动作出造假、骗贷、抽贷、停贷或收入剔除认定。

## 本地校验

```bash
python3 tools/validate_public_bundle.py
```

校验包括目录结构、SKILL元数据、相对链接、评分脚本、Office模板完整性和公开版敏感标识扫描。

## 贡献与二次开发

建议通过分支或合并请求提交修改，并至少提供一个虚拟测试场景。扩展行业规则时，把详细内容放入`references/`，不要持续膨胀`SKILL.md`。新增确定性脚本时，应同时提供样例输入和可复现验证。

## 许可证

本项目采用Apache License 2.0。使用、修改和再分发时，请同时保留许可证、风险边界和免责声明。许可证不构成对授信判断、会计结论或合规适用性的保证。
