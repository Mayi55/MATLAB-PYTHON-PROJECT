function result = detectMultipleRoots(f, method, xStart, xEnd, tol, maxIter)
% DETECTMULTIPLEROOTS  Scans full interval, applies chosen method to every bracket found.
%   Returns ALL roots and their iteration tables.

    result.roots         = [];
    result.allIterations = {};
    result.message       = '';

    brackets = scanIntervals(f, xStart, xEnd, 1000);

    if isempty(brackets)
        result.message = 'No sign changes detected in the interval. No roots found.';
        return;
    end

    rawRoots = [];
    allIters = {};

    for k = 1:size(brackets, 1)
        xl_k = brackets(k, 1);
        xu_k = brackets(k, 2);

        try
            switch method
                case {'Incremental Search', 'Bisection'}
                    [root, iters] = bisectionMethod(f, xl_k, xu_k, tol, maxIter);

                case 'False Position'
                    [root, iters] = falsePositionMethod(f, xl_k, xu_k, tol, maxIter);

                case 'Secant'
                    [root, iters] = secantMethod(f, xl_k, xu_k, tol, maxIter);

                otherwise
                    continue;
            end

            if isfinite(root)
                rawRoots(end+1) = root;   %#ok<AGROW>
                allIters{end+1} = iters;  %#ok<AGROW>
            end

        catch
            continue;
        end

    end

    result.roots         = removeDuplicateRoots(rawRoots, tol * 10);
    result.allIterations = allIters;

    if isempty(result.roots)
        result.message = 'Brackets found but no method converged. Try adjusting tolerance or iterations.';
    else
        result.message = sprintf('%d root(s) found in [%.4f, %.4f].', ...
            length(result.roots), xStart, xEnd);
    end

end