function f = createFunctionHandle(exprStr)
    exprStr = strtrim(exprStr);
    if isempty(exprStr)
        error('Equation cannot be empty. Enter something like: x.^3 - x - 1');
    end
    try
        f = str2func(['@(x)', exprStr]);
        f(0);
    catch
        error('Invalid equation: "%s"\nCheck your syntax. Example: x.^3 - x - 1', exprStr);
    end
end