"""发朋友圈（文字 / 图片 / 视频）—— UIA 控件交互示例。

前置条件：
  * 微信 4.x 桌面版已登录并打开主窗口；
  * 屏幕上的微信主窗口可交互（解锁、可见桌面）；
  * 依赖热激活 Qt accessibility gate 后获得的 ``mmui`` UIA 树。

用法：
  python -m wechatauto.demo_publish_moment "今天天气不错"
  python -m wechatauto.demo_publish_moment "配图说明" --media a.jpg b.mp4
  python -m wechatauto.demo_publish_moment "仅自己可见" --privacy 私密
  python -m wechatauto.demo_publish_moment "指定可见" --privacy 谁可以看 --audience 张三
  python -m wechatauto.demo_publish_moment "提醒一下" --remind 张三

注意：脚本会真的发表朋友圈；调试时建议加 ``--privacy 私密``（仅自己可见）。
支持文字 + 图片/视频（``media`` 传本地路径）、``privacy`` 公开/私密/谁可以看/
不给谁看，以及 ``--remind`` 提醒谁看；联系人按显示名选择（不支持标签）。
"""
from __future__ import annotations

import argparse
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')  # 勿改用 TextIOWrapper 重包装


def main() -> int:
    parser = argparse.ArgumentParser(description='发表朋友圈（UIA 控件路线）')
    parser.add_argument('text', nargs='?', default='', help='朋友圈正文（可省略，但有图片/视频时通常需要）')
    parser.add_argument('--media', nargs='*', metavar='PATH', help='图片/视频文件路径，可传多个')
    parser.add_argument('--privacy', choices=('公开', '私密', '谁可以看', '不给谁看'),
                        default='公开', help='谁可以看（默认 公开）')
    parser.add_argument('--audience', nargs='*', metavar='NAME',
                        help='privacy 为 谁可以看/不给谁看 时的联系人显示名')
    parser.add_argument('--remind', nargs='*', metavar='NAME',
                        help='提醒谁看的联系人显示名')
    args = parser.parse_args()

    try:
        from wechatauto import WeChat
    except Exception as e:
        print(f'导入 wechatauto 失败：{e}')
        return 2

    wx = WeChat()
    print(f'账号: {wx.nickname or getattr(wx, "_wxid", "")}')
    moments = wx.Moment
    if moments is None:
        print('UIA 树不可用：无法发表朋友圈（本机未热激活出 mmui 节点）。')
        return 1

    r = moments.Publish(text=args.text, media=args.media, privacy=args.privacy,
                        audience=args.audience, remind=args.remind)
    ok = getattr(r, 'is_success', None)
    print(f'发表结果: {ok} {r.get("message") if isinstance(r, dict) else r}')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
