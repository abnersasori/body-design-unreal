using UnrealBuildTool;
public class BodyDesignEditorTarget : TargetRules
{
	public BodyDesignEditorTarget(TargetInfo Target) : base(Target) { Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest; ExtraModuleNames.Add("BodyDesign"); }
}
