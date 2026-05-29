function result = solveRootController(app)
    result.success    = false;
    result.roots      = [];
    result.iterations = {};
    result.method     = '';
    result.message    = '';
    result.colNames   = {};

    try
        [valid, msg] = validateRootInputs(app);
        if ~valid
            result.message = msg;
            return;
        end

        f       = createFunctionHandle(app.EquationField.Value);
        method  = app.MethodDropDown.Value;
        x1      = app.Input1Field.Value;
        x2      = app.Input2Field.Value;
        tol     = app.ToleranceField.Value;
        maxIter = app.MaxIterField.Value;
        result.method = method;

        % ================================================================
        % INCREMENTAL SEARCH
        % ================================================================
        if strcmp(method, 'Incremental Search')
            result.colNames = {'Iteration','xl','dx','xu','f(xl)','f(xu)','f(xl)*f(xu)','Remarks'};
        
            [firstRoot, iters] = incrementalMethod(f, x1, x2, maxIter, tol);
            result.iterations  = {iters};
        
            % Extract roots directly from iteration table
            allRoots     = [];
            lastRefineXu = NaN;
        
            for row = 1:size(iters, 1)
                remark = iters{row, 8};
        
                if contains(remark, 'Exact Root Found')
                    % Exact root — read from table
                    fxl  = iters{row, 5};
                    xl_k = iters{row, 2};
                    xu_k = iters{row, 4};
                    if abs(fxl) < tol
                        allRoots(end+1) = xl_k; %#ok<AGROW>
                    else
                        allRoots(end+1) = xu_k; %#ok<AGROW>
                    end
        
                elseif contains(remark, 'Revert') || contains(remark, 'Bisect')
                    % Refine row — track the latest xu (midpoint)
                    lastRefineXu = iters{row, 4};
        
                    % Check if this is the last refine row
                    isLast = (row == size(iters, 1)) || ...
                        (~contains(iters{row+1, 8}, 'Revert') && ...
                         ~contains(iters{row+1, 8}, 'Bisect'));
        
                    if isLast && isfinite(lastRefineXu)
                        allRoots(end+1) = lastRefineXu; %#ok<AGROW>
                        lastRefineXu    = NaN;
                    end
                end
            end
        
            % Fallback to firstRoot if nothing extracted
            if isempty(allRoots) && isfinite(firstRoot)
                allRoots = firstRoot;
            end
        
            allRoots       = snapExactRoots(f, allRoots, tol);
            result.roots   = removeDuplicateRoots(allRoots, tol * 10);
            result.message = sprintf('%d root(s) found | Incremental Search', numel(result.roots));
        % ================================================================
        % BISECTION
        % ================================================================
        elseif strcmp(method, 'Bisection')
            result.colNames = {'Iteration','xl','xr','xu','f(xl)','f(xr)','|Ea|%','f(xl)*f(xr)','Remarks'};

            fxl = f(x1);
            fxu = f(x2);

            if fxl * fxu > 0
                result.message = sprintf(['No sign change between xl=%.4f and xu=%.4f. ' ...
                    'Bisection requires f(xl)×f(xu) < 0. Please provide a valid bracket.'], x1, x2);
                return;
            end

            [~, primaryIters] = bisectionMethod(f, x1, x2, tol, maxIter);
            result.iterations = {primaryIters};

            scoutStart = x1 - 10;
            scoutEnd   = x2 + 10;
            scoutDx    = (scoutEnd - scoutStart) / 1000;
            [intervals, ~] = incrementalSearch(f, scoutStart, scoutDx, 1000, tol);

            allRoots = [];
            for k = 1:size(intervals, 1)
                xl_k = intervals(k, 1);
                xu_k = intervals(k, 2);
                if abs(f(xl_k)) < tol
                    allRoots(end+1) = xl_k; %#ok<AGROW>
                elseif abs(f(xu_k)) < tol
                    allRoots(end+1) = xu_k; %#ok<AGROW>
                else
                    try
                        [r, ~] = bisectionMethod(f, xl_k, xu_k, tol, maxIter);
                        if isfinite(r)
                            allRoots(end+1) = r; %#ok<AGROW>
                        end
                    catch
                    end
                end
            end
            allRoots = snapExactRoots(f, allRoots, tol);
            result.roots   = removeDuplicateRoots(allRoots, tol * 10);
            result.message = sprintf('%d root(s) found | Bisection in [%.4f, %.4f]', ...
                numel(result.roots), x1, x2);

        % ================================================================
        % FALSE POSITION
        % ================================================================
        elseif strcmp(method, 'False Position')
            result.colNames = {'Iteration','xl','xu','xr','f(xl)','f(xu)','f(xr)','Ea(%)','f(xl)*f(xr)','Remarks'};

            fxl = f(x1);
            fxu = f(x2);

            if fxl * fxu > 0
                result.message = sprintf(['No sign change between xl=%.4f and xu=%.4f. ' ...
                    'False Position requires f(xl)×f(xu) < 0. Please provide a valid bracket.'], x1, x2);
                return;
            end

            [~, primaryIters] = falsePositionMethod(f, x1, x2, tol, maxIter);
            result.iterations = {primaryIters};

            scoutStart = x1 - 10;
            scoutEnd   = x2 + 10;
            scoutDx    = (scoutEnd - scoutStart) / 1000;
            [intervals, ~] = incrementalSearch(f, scoutStart, scoutDx, 1000, tol);

            allRoots = [];
            for k = 1:size(intervals, 1)
                xl_k = intervals(k, 1);
                xu_k = intervals(k, 2);
                if abs(f(xl_k)) < tol
                    allRoots(end+1) = xl_k; %#ok<AGROW>
                elseif abs(f(xu_k)) < tol
                    allRoots(end+1) = xu_k; %#ok<AGROW>
                else
                    try
                        [r, ~] = falsePositionMethod(f, xl_k, xu_k, tol, maxIter);
                        if isfinite(r)
                            allRoots(end+1) = r; %#ok<AGROW>
                        end
                    catch
                    end
                end
            end
            allRoots = snapExactRoots(f, allRoots, tol);
            result.roots   = removeDuplicateRoots(allRoots, tol * 10);
            result.message = sprintf('%d root(s) found | False Position in [%.4f, %.4f]', ...
                numel(result.roots), x1, x2);

        % ================================================================
        % NEWTON-RAPHSON
        % ================================================================
        elseif strcmp(method, 'Newton-Raphson')
            result.colNames = {'Iteration','xi','f(xi)','f''(xi)','xi+1','Ea(%)','Remarks'};

            [~, primaryIters] = newtonRaphsonMethod(f, x1, tol, maxIter);
            result.iterations = {primaryIters};

            scoutStart = x1 - 10;
            scoutEnd   = x1 + 10;
            scoutDx    = (scoutEnd - scoutStart) / 1000;
            [intervals, ~] = incrementalSearch(f, scoutStart, scoutDx, 1000, tol);

            allRoots = [];
            for k = 1:size(intervals, 1)
                xl_k = intervals(k, 1);
                xu_k = intervals(k, 2);
                xMid = (xl_k + xu_k) / 2;
                if abs(f(xl_k)) < tol
                    allRoots(end+1) = xl_k; %#ok<AGROW>
                elseif abs(f(xu_k)) < tol
                    allRoots(end+1) = xu_k; %#ok<AGROW>
                else
                    try
                        [r, ~] = newtonRaphsonMethod(f, xMid, tol, maxIter);
                        if isfinite(r)
                            allRoots(end+1) = r; %#ok<AGROW>
                        end
                    catch
                    end
                end
            end
            allRoots = snapExactRoots(f, allRoots, tol);
            result.roots   = removeDuplicateRoots(allRoots, tol * 10);
            result.message = sprintf('%d root(s) found | Newton-Raphson from xi=%.4f', ...
                numel(result.roots), x1);

        % ================================================================
        % SECANT
        % ================================================================
        elseif strcmp(method, 'Secant')
            result.colNames = {'Iteration','x(i-1)','xi','x(i+1)','f(x(i-1))','f(xi)','f(x(i+1))','Ea(%)','Remarks'};

            if abs(f(x1) - f(x2)) < eps
                result.message = sprintf(['f(x0)=f(x1) causes division by zero. ' ...
                    'Please choose different x0 and x1 values.']);
                return;
            end

            [~, primaryIters] = secantMethod(f, x1, x2, tol, maxIter);
            result.iterations = {primaryIters};

            scoutStart = min(x1,x2) - 10;
            scoutEnd   = max(x1,x2) + 10;
            scoutDx    = (scoutEnd - scoutStart) / 1000;
            [intervals, ~] = incrementalSearch(f, scoutStart, scoutDx, 1000, tol);

            allRoots = [];
            for k = 1:size(intervals, 1)
                xl_k = intervals(k, 1);
                xu_k = intervals(k, 2);
                if abs(f(xl_k)) < tol
                    allRoots(end+1) = xl_k; %#ok<AGROW>
                elseif abs(f(xu_k)) < tol
                    allRoots(end+1) = xu_k; %#ok<AGROW>
                else
                    try
                        [r, ~] = secantMethod(f, xl_k, xu_k, tol, maxIter);
                        if isfinite(r)
                            allRoots(end+1) = r; %#ok<AGROW>
                        end
                    catch
                    end
                end
            end
            allRoots = snapExactRoots(f, allRoots, tol);
            result.roots   = removeDuplicateRoots(allRoots, tol * 10);
            result.message = sprintf('%d root(s) found | Secant in [%.4f, %.4f]', ...
                numel(result.roots), min(x1,x2), max(x1,x2));
        end

        % Final cleanup
        if ~isempty(result.roots)
            result.roots = result.roots(isfinite(result.roots));
        end

        if isempty(result.roots)
            result.message = 'No root found. Try different interval or initial values.';
            result.success  = false;
        else
            result.success = true;
        end

    catch ME
        result.message = ME.message;
    end
end

% ============================================================
function allRoots = snapExactRoots(f, allRoots, tol)
    for k = 1:length(allRoots)
        rounded = round(allRoots(k));
        if abs(f(rounded)) < tol
            allRoots(k) = rounded;
        end
    end
end

% ============================================================
function roots = removeDuplicateRoots(rawRoots, tol)
    if isempty(rawRoots), roots = []; return; end
    rawRoots = sort(rawRoots);
    roots = rawRoots(1);
    for i = 2:length(rawRoots)
        if abs(rawRoots(i) - roots(end)) > tol
            roots(end+1) = rawRoots(i); %#ok<AGROW>
        else
            if abs(rawRoots(i) - round(rawRoots(i))) < ...
               abs(roots(end) - round(roots(end)))
                roots(end) = rawRoots(i);
            end
        end
    end
end