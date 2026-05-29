function f = parseEquation(equation)

try

    f = str2func(['@(x)',equation]);

    test = f(1);

    if ~isnumeric(test)
        error('Equation output invalid');
    end

catch

    error('Invalid equation syntax');

end

end
