function [root, results] = incrementalMethod(f, xl, dx, maxIter, tol, findAll)
% INCREMENTALMETHOD
% findAll = true  → find ALL roots (default)
% findAll = false → stop after first root

    if nargin < 5, tol = 1e-6; end
    if nargin < 6, findAll = true; end  % default: find all roots

    root         = NaN;
    results      = {};
    x1           = xl;
    origDx       = dx;
    lastRootIter = -2;

    for iter = 1:maxIter
        xu   = x1 + origDx;
        fxl  = f(x1);
        fxu  = f(xu);
        test = fxl * fxu;

        if test > 0
            results = [results; {iter, x1, origDx, xu, fxl, fxu, test, ...
                'No Sign Change – Continue to Next Interval'}]; %#ok<AGROW>

            % Stop after 1 clean step past last root
            if lastRootIter > 0 && iter >= lastRootIter
                break;
            end
            x1 = xu;

        elseif test == 0
            r = xu;
            results = [results; {iter, x1, origDx, xu, fxl, fxu, 0, ...
                sprintf('Exact Root Found at x = %.4f', r)}]; %#ok<AGROW>
            if isnan(root), root = r; end

            if ~findAll
                % Single root mode — stop immediately
                x1 = xu;
                xu2  = x1 + origDx;
                fxl2 = f(x1);
                fxu2 = f(xu2);
                results = [results; {iter+1, x1, origDx, xu2, fxl2, fxu2, ...
                    fxl2*fxu2, 'No Sign Change – Continue to Next Interval'}]; %#ok<AGROW>
                break;
            end

            lastRootIter = iter + 1;
            x1 = xu;

        else
            % Sign change — refine with bisection
            results = [results; {iter, x1, origDx, xu, fxl, fxu, test, ...
                'Sign Change Detected – Refining...'}]; %#ok<AGROW>

            a   = x1;
            b   = xu;
            mid = (a + b) / 2;
            for sub = 1:200
                mid  = (a + b) / 2;
                fmid = f(mid);
                fa   = f(a);
                prod = fa * fmid;

                results = [results; {sprintf('refine %d', sub), ...
                a, mid-a, mid, fa, fmid, prod, ...
                'Revert to xl & Consider Smaller Interval'}]; %#ok<AGROW>

                if abs(fmid) < tol || (b - a) < tol * 0.1
                    break;
                end
                if prod < 0
                    b = mid;
                else
                    a = mid;
                end
            end

            if isnan(root), root = mid; end

            if ~findAll
                % Single root mode — stop immediately
                x1   = xu;
                xu2  = x1 + origDx;
                fxl2 = f(x1);
                fxu2 = f(xu2);
                results = [results; {iter+1, x1, origDx, xu2, fxl2, fxu2, ...
                    fxl2*fxu2, 'No Sign Change – Continue to Next Interval'}]; %#ok<AGROW>
                break;
            end

            lastRootIter = iter + 1;
            x1 = xu;
        end
    end

    if isnan(root) && ~isempty(results)
        root = results{end, 4};
    end
end