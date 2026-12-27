using UnrealBuildTool;
public class BodyDesignTarget : TargetRules
{
	public BodyDesignTarget(TargetInfo Target) : base(Target) { Type = TargetType.Game; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest; ExtraModuleNames.Add("BodyDesign"); }
}
