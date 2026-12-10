function add (a, b) {
    return a+b;
}

function subtract(a, b) {
    return a-b;
}

function multiply(a, b) {
    return a*b;
}

function divide(a, b) {
    return a/b;
}

function inputFormula() {
    return prompt("계산식을 입력하시오. (예시: 1 + 1 * 4)");
}

function calculate(formula) {
    const tokens = formula.trim().split(/\s+/);
    if (tokens.length < 3 || tokens.length % 2 === 0) {      // tokens.length % 2 === 0 : 토큰 개수가 짝수인지?
        return "잘못된 계산식이 입력되었습니다.";
    }


    // 1단계 : 곱셈과 나눗셈 먼저 처리

    const intermediateTokens = [];
    let i=0;
    while (i < tokens.length) {
        const token = tokens[i];
        if (token === "*" || token ==="/") {
            const left = Number(intermediateTokens.pop());
            const operator = token;
            const right = Number(tokens[i + 1]);

            if (isNaN(left) || isNaN(right)) 
                return "잘못된 숫자가 입력되었습니다.";

            let res;            // res : result의 줄임말, 계산 결과를 담을 빈 상자
            if (operator ==="*") {
                res = multiply(left, right);
            } else {
                if (right === 0) return "0으로 나눌 수 없습니다.";
                res = divide(left, right);
            }
            intermediateTokens.push(res);
            i += 2; // 계산한 결과를 건너 뛰는것 -> *을 처리할때 오른쪽 숫자도 이미 써버렸으니 건너 뛰어야함
        } else {
            intermediateTokens.push(token);
            i++     // *나 /가 아닌것들은 아직 계산하면 안되니까 결과배열(intermediateTokens)에 그대로 옮기는것. 한칸만 이동.
        }
    }

    // 2단계 : 덧셈과 뺄셈 처리
    let result = Number(intermediateTokens[0]);
    if (isNaN(result)) return "잘못된 숫자가 입력되었습니다.";

    for (let j = 1; j < intermediateTokens.length; j +=2) {
        const operator = intermediateTokens[j];
        const nextValue = Number(intermediateTokens[j+1]);

        if (isNaN(nextValue)) return "잘못된 숫자가 입력되었습니다.";

        if (operator === "+") {
            result = add(result, nextValue);
        }else if (operator === "-") {
            result = subtract(result, nextValue);
        }else {                                                     // *, /, -, +를 이미 다 썼는데 예상치 못한 기호가 들어가면 에러 메세지주는것. 
            return `예외 발생: ${operator}`;                          // ${} 안에 변수를 넣으려면 ""가 아닌 `` (백틱)으로 감싸야함!
        }
    }
    return result;      // 반복이 끝나면 최종 결과 돌려줌. 계산 완료!
}

function start(formula) {           // start가 함수 이름이고, formula는 받는 값
    // start : 함수이름 , formula(공식, 계산식) : 함수가 받는 값의 이름 
    let input = formula;
    
    if (!input) {
        input = inputFormula();
    }

    if (!input) {
        console.log("계산식을 입력해주세요.");              // console.log() : 개발자 도구 콘솔 (화면에 팝업 안 뜸)
        return;
    }
    const result = calculate(input);                  // 한 번 계산한 결과는 이 함수 안에서 바뀔 일이 없으니까 const
    if (typeof result === "string") {
        console.log(`에러발생: ${result}`);
    } else {
        console.log(`결과: ${result}`);
    }
}



