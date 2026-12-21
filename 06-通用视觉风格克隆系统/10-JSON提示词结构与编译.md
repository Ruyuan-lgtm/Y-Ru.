# JSON 提示词结构与编译

完整空白文件见[生成提示词.json](./templates/生成提示词.json)。它组织一次生成意图，来源与验收依据保留在[三记录](./06-记录契约与字段迁移.md)中。模板采用稳定英文键名，中文稿和英文稿只翻译描述值。这里给出格式约定，不宣称任何平台原生解析这些字段。

## 顶层字段

| 键 | 类型 | 填写内容 |
|---|---|---|
| metadata | object | 方法、档案、任务版本，模式与语言 |
| style | object | 十三项在本次画面中的表达，引用 rule_ids |
| character | object 或 null | 有人物时填写身份与状态，无人物时说明不适用 |
| environment | object | 场景、时间、氛围、纵深和主体空间关系 |
| narrative | object | 受众、意图、关系、张力、路径、落点及序列作用 |
| mood | object 或 null | 有依据的主次感受和复杂性，无关时注明原因 |
| technical | object | 画幅、尺寸、景别、格式、数量、原文与负向限制 |
| adaptation | object | 本次配色、材料、疏密及焦点的迁移决定 |
| constraints | object | 保护规则、实际要求及不适用字段 |

六个表达对象 style、character、environment、narrative、mood、technical 保留插画课程的分工，metadata、adaptation、constraints 提供本次来源、迁移和约束上下文。不能按顶层键数量判断观察维度覆盖率。

## style 与十三项对应

| 仓库字段 | JSON 路径 |
|---|---|
| 01 风格本体 | medium、narrative_stance，参考名称另记 artist_reference / movement |
| 02 色彩 | color_palette |
| 03 光线 | light_logic |
| 04 构图 | composition |
| 05 尺度 | scale_relationships |
| 06 造型线质 | form_language、line_quality |
| 07 边缘 | edge_control |
| 08 完成度 | finish_distribution |
| 09 材质肌理 | material_texture |
| 10 主体场景规则 | subject_environment_rules |
| 11 密度 | detail_density |
| 12 视觉锚点 | visual_anchor_rules |
| 13 张力 | visual_tension_rules |
| 14 / 15 扩展 | extensions.typography / symbol_geometry |
| 16 负向限制 | technical.negative_constraints |

表中未带顶层的路径均位于 style 下。style 中保存关系，本次谁承担关系写到 character、environment、narrative。规则 ID 将两者连起来，相同要求保留一个权威表述。

## 人物、情绪与序列对象

character 启用后可填写 identity、face、posture、expression、gaze、costume、distinctive_feature。身份结构和辨识标记与当前姿态、视线分开。产品等其他主体在任务 requirements 和 environment.relation_to_subject 中描述，必要时按主体类型增设对象并注明契约版本。

mood 启用后可填写 primary、secondary、complexity，分别说明感受及其可见承载者。没有次情绪依据时可留 null 并写原因，不硬造复合情绪。

narrative.sequence 启用后记录 frame_id、position、function、relation_to_previous、shared_rule_ids。单图保持 null。首帧说明起始作用，后续帧核对关系是否在画面中可读。

constraints.requirements 的每项含 id、statement、priority、source、acceptance。technical.exact_text 保存要求逐字出现的原文，翻译其他描述时原文按任务要求保留。negative_constraints 逐项说明禁止对象和范围。

## 三版本编译

1. 先填写并校验中文稿。用 null 标未知，空数组标尚未填报或没有条目，原因写入 inapplicable_fields 或任务记录。
2. 生成英文稿，language 改为 en。键、ID、数字、规则引用、准确文案和否定作用域保持一致，描述值翻译。
3. 生成中文自然语言稿，依次组织意图、核心规则、本次主体与环境、路径张力、迁移决定、规格和必要限制。不能遗漏保护项。
4. 对照三稿的相同规则 ID，检查数值与单位、主客体、画幅、文字、数量、关系和否定范围。有差异时回到同一任务源修改并重新编译。
5. 按实际工具能力提交 JSON 文本或自然语言文本。只保存确实提交的版本，工具返回结果与原始档案分别归档。

字段详略便于整理重点，但不能赋予可量化的模型权重。重复提示词无法保证画法稳定。支持参数须查实际入口并通过任务结果复核，不默认使用某个参考权重。

## 三层校验

格式层检查双引号、逗号、括号、数据类型与转义换行。JSON 内不写注释、尾逗号或未加引号的中文占位符。

语义层检查实际任务是否完整，人物身份与状态是否混合，原图题材是否误锁，核心与项目要求是否冲突，数字是否有口径，各个 ID 是否能找到依据。null 不等于不适用，关键未知需要显式处理。

执行层检查工具接受哪些输入、参考用途是否正确、转换后有无漏项，并验证实际产物。语法正确、语义清楚和结果通过分别记录。

## 更新与复用

更换主题重新填写 adaptation 及本次内容，核对核心条件是否仍适用。修改核心产生派生档案。局部修订记录父任务、目标和保护范围。三版本全部更新后仍需验收新产物，不能沿用旧产物的通过状态。
