unit uItem;

interface

type
  // TItem object - one item from the catalogue (a row from tblItems)
  TItem = class
  private
    fItemID: Integer;
    fCategoryID: Integer;
    fPrice: Currency;
    fItemName: String;
    fCategoryName: String;  // looked up separately from tblCategories
    fDescription: String;
    fImagePath: String;     // file name only, kept in the PICS\ folder
  public
    constructor Create(iItemID, iCategoryID: Integer; rPrice: Currency;
      sItemName, sCategoryName, sDescription, sImagePath: String);
    function GetItemID: Integer;
    function GetCategoryID: Integer;
    function GetItemName: String;
    function GetCategoryName: String;
    function GetDescription: String;
    function GetPrice: Currency;
    function GetImagePath: String;
  end;

implementation

constructor TItem.Create(iItemID, iCategoryID: Integer; rPrice: Currency;
  sItemName, sCategoryName, sDescription, sImagePath: String);
begin
  fItemID := iItemID;
  fCategoryID := iCategoryID;
  fPrice := rPrice;
  fItemName := sItemName;
  fCategoryName := sCategoryName;
  fDescription := sDescription;
  fImagePath := sImagePath;
end;

function TItem.GetItemID: Integer;
begin
  Result := fItemID;
end;

function TItem.GetCategoryID: Integer;
begin
  Result := fCategoryID;
end;

function TItem.GetItemName: String;
begin
  Result := fItemName;
end;

function TItem.GetCategoryName: String;
begin
  Result := fCategoryName;
end;

function TItem.GetDescription: String;
begin
  Result := fDescription;
end;

function TItem.GetPrice: Currency;
begin
  Result := fPrice;
end;

function TItem.GetImagePath: String;
begin
  Result := fImagePath;
end;

end.
