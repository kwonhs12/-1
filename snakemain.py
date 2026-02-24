user = input("모드 선택 (pvp/pve/special_pvp) : ")

if user == "pvp":
    import snakepvp
    snakepvp.play_pvp()  # 혹은 play_pvp()
elif user == "pve":
    import snakepve
    snakepve.play_game()

else:
    import snake_jagi
    snake_jagi.play_pvp()