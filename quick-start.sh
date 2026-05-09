#!/bin/bash
# Learning Recommendation System - Quick Start Commands

echo "================================"
echo "LearnHub - Quick Start Guide"
echo "================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Menu
show_menu() {
    echo ""
    echo "What would you like to do?"
    echo "1. Setup virtual environment"
    echo "2. Install dependencies"
    echo "3. Create MySQL database"
    echo "4. Configure environment"
    echo "5. Run Flask application"
    echo "6. Run with Docker"
    echo "7. View project structure"
    echo "8. Start fresh (clean setup)"
    echo "9. Exit"
    echo ""
}

# Setup virtual environment
setup_venv() {
    echo -e "${YELLOW}Setting up virtual environment...${NC}"
    
    if [[ "$OSTYPE" == "win32" || "$OSTYPE" == "cygwin" ]]; then
        python -m venv venv
        echo -e "${GREEN}Virtual environment created!${NC}"
        echo "To activate, run: venv\Scripts\activate"
    else
        python3 -m venv venv
        source venv/bin/activate
        echo -e "${GREEN}Virtual environment created and activated!${NC}"
    fi
}

# Install dependencies
install_deps() {
    echo -e "${YELLOW}Installing Python dependencies...${NC}"
    pip install --upgrade pip
    pip install -r requirements.txt
    echo -e "${GREEN}Dependencies installed successfully!${NC}"
}

# Create MySQL database
create_database() {
    echo -e "${YELLOW}Creating MySQL database...${NC}"
    echo "Make sure MySQL is running!"
    echo ""
    echo "Option 1: Using MySQL CLI"
    echo "  mysql -u root -p < database.sql"
    echo ""
    echo "Option 2: Using MySQL Workbench"
    echo "  1. Open MySQL Workbench"
    echo "  2. File -> Open SQL Script -> database.sql"
    echo "  3. Click Execute"
    echo ""
    read -p "Press Enter after database is created..."
    echo -e "${GREEN}Database setup complete!${NC}"
}

# Configure environment
configure_env() {
    echo -e "${YELLOW}Configuring environment variables...${NC}"
    
    if [ -f ".env" ]; then
        echo -e "${YELLOW}.env file already exists${NC}"
        read -p "Do you want to overwrite it? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            return
        fi
    fi
    
    cp .env.example .env
    echo -e "${YELLOW}Please edit .env file with your settings:${NC}"
    echo "  MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, etc."
    
    if command -v nano &> /dev/null; then
        read -p "Do you want to edit .env now? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            nano .env
        fi
    fi
    
    echo -e "${GREEN}Environment configured!${NC}"
}

# Run Flask application
run_flask() {
    echo -e "${YELLOW}Starting Flask application...${NC}"
    echo "Application will be available at: http://localhost:5000"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo ""
    
    if [[ "$OSTYPE" == "win32" || "$OSTYPE" == "cygwin" ]]; then
        python app.py
    else
        python3 app.py
    fi
}

# Run with Docker
run_docker() {
    echo -e "${YELLOW}Starting with Docker...${NC}"
    
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}Docker is not installed!${NC}"
        echo "Install from: https://www.docker.com/products/docker-desktop"
        return
    fi
    
    echo "Building Docker image..."
    docker build -t learning-platform .
    
    echo "Starting containers..."
    docker-compose up
    
    echo -e "${GREEN}Application started!${NC}"
    echo "Available at: http://localhost:8000"
}

# View project structure
view_structure() {
    echo -e "${YELLOW}Project Structure:${NC}"
    echo ""
    tree -L 2 -I '__pycache__|*.pyc' 2>/dev/null || {
        find . -maxdepth 2 -type f -name "*.py" -o -name "*.html" -o -name "*.css" -o -name "*.js" | sort | head -20
    }
}

# Clean setup
clean_setup() {
    echo -e "${YELLOW}Starting fresh setup...${NC}"
    echo ""
    
    # Remove virtual environment
    if [ -d "venv" ]; then
        echo "Removing virtual environment..."
        rm -rf venv
    fi
    
    # Remove .env
    if [ -f ".env" ]; then
        echo "Removing .env file..."
        rm .env
    fi
    
    # Clean Python cache
    find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null
    find . -type f -name "*.pyc" -delete 2>/dev/null
    
    echo -e "${GREEN}Clean setup complete!${NC}"
    echo ""
    echo "Now running setup steps..."
    echo ""
    
    setup_venv
    install_deps
    configure_env
    
    echo ""
    echo -e "${GREEN}Setup complete! Next steps:${NC}"
    echo "1. Create MySQL database: mysql -u root -p < database.sql"
    echo "2. Run application: python app.py"
}

# Main menu loop
while true; do
    show_menu
    read -p "Enter your choice [1-9]: " choice
    
    case $choice in
        1)
            setup_venv
            ;;
        2)
            install_deps
            ;;
        3)
            create_database
            ;;
        4)
            configure_env
            ;;
        5)
            run_flask
            ;;
        6)
            run_docker
            ;;
        7)
            view_structure
            ;;
        8)
            clean_setup
            ;;
        9)
            echo -e "${GREEN}Goodbye!${NC}"
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid choice!${NC}"
            ;;
    esac
done
