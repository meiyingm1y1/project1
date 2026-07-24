// 剧情类型定义

export type SceneType =
  | "SCENE_INTRO"
  | "SCENE_INSPECT"
  | "SCENE_FORENSICS"
  | "SCENE_HARDENING"
  | "SCENE_CRISIS"
  | "SCENE_REPORT"
  | "SCENE_COMPLETE";

export const SCENE_LABELS: Record<SceneType, string> = {
  SCENE_INTRO: "场景导入",
  SCENE_INSPECT: "系统安全排查",
  SCENE_FORENSICS: "安全溯源取证",
  SCENE_HARDENING: "系统安全加固",
  SCENE_CRISIS: "危机处理",
  SCENE_REPORT: "报告总结",
  SCENE_COMPLETE: "训练完成",
};

export const SCENE_DESCRIPTIONS: Record<SceneType, string> = {
  SCENE_INTRO: "某关键基础设施单位的 Web 服务器被黑客入侵，首页被篡改。领导要求你在 2 小时内完成应急处置。",
  SCENE_INSPECT: "对系统进行安全排查，发现异常进程、SUID 提权文件、后门账户等入侵痕迹。",
  SCENE_FORENSICS: "深入分析攻击路径，从日志中还原攻击者的操作过程，定位漏洞来源。",
  SCENE_HARDENING: "修复发现的安全漏洞，加固系统配置，防止再次被入侵。",
  SCENE_CRISIS: "由于关键步骤遗漏，事态升级！数据可能已泄露，媒体开始关注。",
  SCENE_REPORT: "总结应急处置过程，生成安全事件报告。",
  SCENE_COMPLETE: "训练完成！查看你的表现评估和安全建议。",
};

export interface DecisionOption {
  id: string;
  label: string;
  description: string;
  next_scene: SceneType;
}