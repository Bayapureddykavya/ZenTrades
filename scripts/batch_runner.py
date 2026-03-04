import sys
from pathlib import Path
from engine import PipelineEngine, DemoStrategy, UpdateStrategy

def main():
    if len(sys.argv) < 2:
        print("Usage: python batch_runner.py [demo|onboarding|forms]")
        sys.exit(1)

    mode = sys.argv[1]
    base_dir = Path(__file__).resolve().parent.parent
    
    engine = PipelineEngine(base_dir)

    routes = {
        "demo": (base_dir / "data" / "demo", DemoStrategy()),
        "onboarding": (base_dir / "data" / "onboarding", UpdateStrategy()),
        "forms": (base_dir / "data" / "forms", UpdateStrategy())
    }

    if mode not in routes:
        engine.logger.error(f"Invalid mode: {mode}")
        sys.exit(1)

    input_folder, strategy = routes[mode]
    engine.logger.info(f"Starting batch runner in {mode} mode")
    engine.run(input_folder, strategy)
    engine.logger.info("Batch processing complete.")

if __name__ == "__main__":
    main()