function [intervals, results] = incrementalSearch(f, xStart, dx, maxIter, tol)
    if nargin < 5, tol = 1e-6; end

    intervals = [];
    results   = {};
    x1        = xStart;
    step      = dx;
    iter      = 0;

    while iter < maxIter
        xu   = x1 + step;
        fxl  = f(x1);
        fxu  = f(xu);
        test = fxl * fxu;
        iter = iter + 1;

        if test > 0
            % No sign change — move forward
            results = [results; {iter, x1, step, xu, fxl, fxu, test, 'No Sign Change'}]; %#ok<AGROW>
            if abs(fxu) < tol
                % Exact root at xu
                intervals = [intervals; x1, xu]; %#ok<AGROW>
                x1   = xu + dx;
                step = dx;
            else
                x1 = xu;
            end

        elseif test < 0
            % Sign change — record bracket IMMEDIATELY, no step reduction
            results = [results; {iter, x1, step, xu, fxl, fxu, test, 'Sign Change Detected'}]; %#ok<AGROW>
            intervals = [intervals; x1, xu]; %#ok<AGROW>
            x1   = xu + dx;  % advance past this bracket
            step = dx;       % reset step

        else
            % Exact zero at xu
            results = [results; {iter, x1, step, xu, fxl, fxu, test, 'Exact Root Found'}]; %#ok<AGROW>
            intervals = [intervals; x1, xu]; %#ok<AGROW>
            x1   = xu + dx;
            step = dx;
        end
    end
end