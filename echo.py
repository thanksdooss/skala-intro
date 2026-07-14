def start_echo():
    print("🤖 에코 프로그램을 시작합니다.")
    print("아무 문장이나 입력해 보세요. ('종료'를 입력하면 프로그램이 꺼집니다)")
    print("-" * 50)

    while True:
        # 사용자로부터 입력 받기
        user_input = input("입력 💬 : ")
        
        # '종료'가 입력되면 무한 루프 탈출
        if user_input.strip() == '종료':
            print("프로그램을 종료합니다. 수고하셨습니다! 👋")
            break
            
        # 입력한 문장을 그대로 출력
        print(f"출력 📢 : {user_input}\n")

if __name__ == "__main__":
    start_echo()