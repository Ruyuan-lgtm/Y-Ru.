# JSON 提示词结构与编译

方法版本 3.1。完整模板见[中文 JSON](./templates/生成提示词.json)和[英文 JSON](./templates/英文生成提示词.json)。字段描述与翻译规则共用[四版本输出契约](./11-四版本输出契约.md)。模板中的 null 表示待填写，不代表已分析完成。

## 顶层结构

| 键 | 用途 |
|---|---|
| metadata | 方法、档案、任务版本，语言、母版或任务稿类型及输入状态 |
| style | 本次具体视觉表达、核心规则、条件规则和可变范围 |
| subject | 通用主体类型、身份、数量、状态、必要特征和关系 |
| character | 有人物时的专有形态与身份描述，无人物可为 null |
| environment | 场景、时间、氛围、纵深及主体关系 |
| narrative | 意图、受众、关系、张力、路径、落点与序列职责 |
| mood | 有证据的主次感受与复杂性，非必需时说明不适用 |
| technical | 画幅、尺寸、景别、格式、数量、准确文案与限制 |
| adaptation | 色彩、材料、疏密及焦点适配结果 |
| constraints | 必须要求、保护项、不适用字段及已知未知项 |
| slots | 通用母版中的可变内容及任务稿的绑定结果 |

## 十三项映射

| 编号 | style 内路径 |
|---|---|
| 01 | medium、narrative_stance，来源另记 artist_reference / movement |
| 02 | color_palette |
| 03 | light_logic |
| 04 | composition |
| 05 | scale_relationships |
| 06 | form_language、line_quality |
| 07 | edge_control |
| 08 | finish_distribution |
| 09 | material_texture |
| 10 | subject_environment_rules |
| 11 | detail_density |
| 12 | visual_anchor_rules |
| 13 | visual_tension_rules |

14、15 分别位于 extensions.typography、extensions.symbol_geometry。16 进入 technical.negative_constraints。颜色中的 dominant、secondary、accent 分别写取值及角色，distribution 写区域关系。数字取值附单位与测量依据，未知用定性描述或 null。

style.invariants 每项含 rule_id、statement、acceptance、source_ids。conditional_rules 每项含 condition、rule_ids。allowed_variations 每项含 target、range、reason。rule_ids 引用风格档案，不重复生成冲突的规则定义。

character 启用后填写 identity、face、posture、expression、gaze、costume、distinctive_feature，和 subject 的同名语义保持一致。mood 启用后填写 primary、secondary、complexity，说明可见承载者，无依据的项可为 null。

narrative.sequence 用于多帧，填写 frame_id、position、function、relation_to_previous、shared_rule_ids。单图为 null，首帧说明起始功能。constraints.requirements 每项含 id、statement、priority、source、acceptance。inapplicable_fields 每项含 path、reason，known_unknowns 每项含 path、impact、blocking、resolution_needed。

## 从母版到任务

1. 保存风格核心、条件与边界，给可变内容建立 slots。
2. 收到主题后核对必需条件，填写 subject、环境与规格，再完成四项适配。
3. 按 slots.target_path 填入真实值并检查类型和约束。必填缺失不能记 ready。
4. 核对核心、内容与规格的兼容性。存在冲突时保留 draft，记录影响及待决定项。
5. 从同一稿编译英文 JSON、中文简易稿与中文完整自然语言稿，核对四版一致。
6. 生成前确认工具接受哪些文本或参数，记录实际提交版本。只有实际产物通过相应检查后才写验收通过。

slots 的 name、target_path、type、required、constraints、value、status 及可选 reason 按[输出契约](./11-四版本输出契约.md)填写。母版只表示复用准备，尚需每次主题绑定和适配。

## 格式、语义与执行检查

JSON 使用双引号、合法类型和转义换行，不放注释、尾逗号或未加引号的占位说明。格式通过后核对字段与真实任务，重点检查原文、主体、关系、比例口径、负向范围及规则引用。

英文翻译维持相同字段结构和保护值，翻译描述值。简易稿可压缩说明，但必须覆盖所有核心和必须要求。自然语言稿不得暗中添加构图或内容。每版独立可用，不用“同上”省略关键条件。

不同工具对结构化文本的处理需要实测，字段长度不代表模型权重。输出格式正确不保证风格保持，仍需参考与产物并排审查。


## 3.1 关系字段

新增 style.identity_definition、cultural_source、regional_controls，补充 light_logic.atmosphere、environment_reflection 及 composition.subject_placement、spatial_relationships。subject 增加 material、color。narrative 增加 attention_hierarchy、tension_relations。constraints.module_coverage 连接十三项、规则与输出路径。所有字段的条目结构、适用范围和旧稿迁移见[VSCF 融合规范](./13-VSCF融合与视觉关系控制.md)。

VSCF 的 format 对应 technical，style_identity 对应风格定义与来源，painting_language 拆入画法、线质、边缘和完成度，material_system 拆分绘制媒介与主体材质。subject_system 对应 subject 及人物专项，anchor_system 对应注意力层级，tension_system 对应张力关系，negative_prompt 按实际任务映射 technical.negative_constraints。未提供的细节保持未知，不通过字段改名声称已完整分析。
