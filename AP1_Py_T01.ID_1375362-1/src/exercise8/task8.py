def main():
    numbers = list(map(int, input().split()))

    print(len(set(numbers[1:])))
    
if __name__=="__main__":
    main()