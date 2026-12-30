unit uDataModule;

interface

uses
  System.SysUtils, System.Classes, Data.DB, Data.Win.ADODB;

type
  TdmMain = class(TDataModule)
    Conn: TADOConnection;

    qryUsers: TADOQuery;         // tblUsers - login and register

    qryItems: TADOQuery;         // tblItems - catalogue grid on the main form
    dsItems: TDataSource;

    qryAdminItems: TADOQuery;    // tblItems - item grid on the admin form
    dsAdminItems: TDataSource;

    qryItemSizes: TADOQuery;     // tblItemSizes - sizes grid on the admin form,
                                  // also used for the size dropdown and stock updates
    dsItemSizes: TDataSource;

    qryCart: TADOQuery;          // tblCart - cart grid, and all other cart actions
    dsCart: TDataSource;

    qryOrders: TADOQuery;        // tblOrders - checkout

    qryOrderItems: TADOQuery;    // tblOrderItems - checkout

    qryLookup: TADOQuery;        // used when one table must look something up
                                  // in another table (e.g. item name for a cart line,
                                  // or a CategoryID for a category name)
  private
  public
  end;

var
  dmMain: TdmMain;

implementation

{$R *.dfm}

end.
