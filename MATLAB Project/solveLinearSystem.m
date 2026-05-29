% =========================
% matrix/solveLinearSystem.m
% =========================

function [result,summary] = ...
    solveLinearSystem(A,b)

[r,c] = size(A);

if r ~= c
    error('Matrix A must be square');
end

if size(b,1) ~= r
    error('Vector b dimensions mismatch');
end

augmented = [A b];

n = size(A,1);

for i = 1:n

    pivot = augmented(i,i);

    if pivot == 0
        error('Zero pivot encountered');
    end

    augmented(i,:) = augmented(i,:) / pivot;

    for j = i+1:n

        factor = augmented(j,i);

        augmented(j,:) = ...
            augmented(j,:) - ...
            factor * augmented(i,:);

    end

end

x = zeros(n,1);

for i = n:-1:1

    x(i) = augmented(i,end);

    for j = i+1:n

        x(i) = x(i) - ...
            augmented(i,j)*x(j);

    end

end

result = x;

summary = ...
    'Linear system solved using Gaussian elimination';

end

