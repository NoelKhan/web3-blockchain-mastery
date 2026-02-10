.PHONY: setup demo clean test help

help:
	@echo "Web3 & Blockchain Mastery - Make Commands"
	@echo ""
	@echo "Available targets:"
	@echo "  setup    - Install Python and Node dependencies"
	@echo "  demo     - Run Web3 demos"
	@echo "  clean    - Remove generated files"
	@echo "  test     - Run test suite"
	@echo "  help     - Show this help message"

setup:
	@echo "Installing Python dependencies..."
	pip install -r requirements.txt
	@echo "Installing Node dependencies..."
	npm install
	@echo "Setup complete!"
	@echo ""
	@echo "Note: Configure blockchain network in .env:"
	@echo "  - ETHEREUM_RPC_URL"
	@echo "  - PRIVATE_KEY (for testing only!)"

demo:
	@echo "Running Web3 demos..."
	@echo "Check individual folders for demos:"
	@echo "  - Smart contracts"
	@echo "  - DeFi protocols"
	@echo "  - NFTs"

clean:
	@echo "Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf build/ dist/ *.egg-info
	rm -rf artifacts/ cache/ typechain-types/
	@echo "Clean complete!"

test:
	@echo "Running tests..."
	pytest -v
	npx hardhat test
	@echo "Tests complete!"
