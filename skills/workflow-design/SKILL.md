---
name: workflow-design
description: 根据业务目标设计、审查 AIOS 工作流 YAML；不自动发布、启用或运行。
---

# 工作流设计

先区分一次性目标与可重复步骤；前者使用目标单。后者确认输入、业务来源、人工确认点、失败恢复和产物，再按 [YAML 规范](references/workflow-yaml-guide.md) 给出完整定义。技能发行时始终携带 references 目录。

校验 ID、步骤引用、分支出口、字段类型、输出结构、外部副作用和权限。能使用目标版本校验器时报告实测结果，否则注明仅静态检查。不得包含真实凭据。

默认只提供草稿。获明确授权且具备 `workflow_propose` 时才以稳定请求号提交提案，保留 review_id、digest。由独立审核身份决定是否启用；不得自审或把待审描述成上线。
