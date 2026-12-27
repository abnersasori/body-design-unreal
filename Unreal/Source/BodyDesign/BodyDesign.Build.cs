using UnrealBuildTool;
public class BodyDesign : ModuleRules
{
	public BodyDesign(ReadOnlyTargetRules Target) : base(Target) { PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs; OptimizeCode = CodeOptimization.Always; PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "Json", "RenderCore", "RHI" }); }
}
