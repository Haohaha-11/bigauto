# BigAuto 安装修复：冲突前置检查与 Windows 真链接

日期：2026-11-27。修改仅限原仓库的 `tools/install.sh`、`tests/test_install.py`；没有改第三方安装器，没有提交或推送，没有写入真实研究项目。

## 安装器这一部分做什么

把 BigAuto 自身和所需的上游 skill 链接进研究项目，记录仓库位置；指定 `--init` 时建立研究、实验和写作目录。输入是项目路径、安装 profile，以及可选的 `--dry-run` / `--init`。预期输出是可用的真实链接、项目级安装记录和缺失的初始模板；已有用户材料必须保留。

## F7：同名用户目录导致“没装上却报成功”

**修复前实际问题。** 目标 `.claude/skills/ba-topic` 已有用户普通目录时，旧脚本打印 skip，却返回 0，还写入其它 skill、模板和 root 指针，最后打印 Done。主 agent 已提供失败回归，完整输出保存在 `install-conflict-before.txt`。

**怎么修。** 在任何项目目录创建、root 指针改写或 skill 安装之前，先扫描所有 BigAuto 自身和 `LINK_DIRS` 上游的目标。已有目录、文件或指向别处的符号链接都列明名字和路径，非零退出；只有已经指向同一个仓库来源的正确链接允许复用。真正创建链接时还会再核对一次目标，避免预检后被换掉时静默覆盖。

ARIS 会自动展开依赖，不能只检查 profile 表面列出的名字。因此将其适配后的只读 dry-run 规划也放在所有项目写入之前；任何依赖冲突先失败，打印 ARIS 详细冲突列表。新项目的规划借用临时空目录，不为预检创建用户目标目录。

**修后结果。** 本轮真实测试确认：BigAuto 本身冲突、普通上游冲突、ARIS skill 冲突、外来符号链接以及 dry-run 遇到冲突，都会拒绝并保留既有内容。ARIS 冲突用例对已存在项目做完整目录/文件/链接快照比较，前后相同，root 指针和其它安装内容没有先写进去。

## GLM F5：Git Bash 的 ln -s 悄悄复制了目录

**修复前实际问题。** 在本机清除子进程的 `MSYS` 设置，执行 `ln -s source link`，返回码 0，目标文件可读，但 Bash `-L` 与 Python `is_symlink()` 都判为 false：它实际复制了目录。证据为 `install-msys-before.json`。旧测试总在测试端设置 nativestrict，把普通启动时的问题藏起来了。

**怎么修。** Windows Git Bash 下，安装器为自己的子进程显式设置 `winsymlinks:nativestrict`，保留其它 MSYS 选项；不修改系统设置或用户持久配置。实际安装前先在临时目录创建并验证真正的符号链接。能力不满足就非零退出，说明需检查 Windows 开发者模式/符号链接权限，并给出探测位置；此时还未写入项目。dry-run 不要求真实安装权限。

测试端不再替安装器设置 MSYS，统一从 unset MSYS 启动；默认完整安装会额外断言 BigAuto 和 ARIS 产物确实是符号链接。

**修后结果。** 当前机器在 unset MSYS 入口下成功创建真正的 BigAuto 和 ARIS 链接，完整安装与第二次安装均通过，项目中人改的状态和选题记录字节不变。当前机器具有原生符号链接能力；本轮没有在一台关闭该权限的真实 Windows 机器上另做验证，不宣称绕过系统权限限制。任何历史复制目录会按普通用户目录处理为冲突，不自动删除或覆盖，更不会建议删除整个 skills 目录。

## 验证与保留边界

稳定版本完整回归：`python -m unittest discover -s tests -p test_install.py -v`，**13/13 通过，耗时 228.425 秒**，日志 `install-after.txt`。覆盖参数错误、配置缺失、各类安装冲突、无写入预演、空格路径、首次安装、重复安装和用户材料保留。每次 subprocess 仍使用 120 秒限制，没有通过无限延长超时掩盖卡顿。

`bash -n tools/install.sh` 与 `git diff --check -- tools/install.sh tests/test_install.py` 均通过。ARIS 多做一轮只读依赖规划有时间成本；最终测试确实等待完整首次安装和重复安装结束，没有以单个冲突用例代替安装成功验证。

首轮中间测试结果保留在 `install-attempt1.txt`：ARIS quiet 隐藏了冲突名，已修正为失败时显示完整预检输出；该轮运行期间改动 shell 文件也使当时的 init 测试读取了不稳定版本。随后停止源码修改，做上述完整稳定重跑；最终通过结论只依据 `install-after.txt`。

## 关于外部复查“dry-run 会不会写锁”的疑点

已有 `test_aris_conflict_rejected_before_bigauto_links_or_root_write` 已实际覆盖：项目事先存在且带用户 skill，执行 ARIS 预检并失败，之后完整快照不变。适配器将上游顶层 `acquire_lock` 调用替换为 `if ! $DRY_RUN; then acquire_lock; fi`，且将全局指针写入调用替换为 `:`。本轮没有改 third_party 文件；无需为已经覆盖的同一场景重复跑一遍来制造更多“通过”数字。

预检保证已有冲突在开始安装前失败，不是整个多进程安装的事务回滚；若预检之后由其它进程改变项目，运行中会拒绝覆盖，但此前已经成功安装的条目可能保留。这没有被报告成“任意故障都零写入”。
