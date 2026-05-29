% =========================
% matrix/matrixAddition.m
% =========================

function [result,summary] = matrixAddition(A,B)

if ~isequal(size(A),size(B))
    error('Matrices must have identical dimensions');
end

result = A + B;

summary = 'Matrix addition completed successfully';

end

