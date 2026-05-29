function roots = removeDuplicateRoots(rawRoots, tol)
    if nargin < 2, tol = 1e-4; end
    if isempty(rawRoots), roots = []; return; end
    rawRoots = sort(rawRoots);
    roots    = rawRoots(1);
    for i = 2:length(rawRoots)
        if abs(rawRoots(i) - roots(end)) > tol
            roots = [roots, rawRoots(i)]; %#ok<AGROW>
        end
    end
end